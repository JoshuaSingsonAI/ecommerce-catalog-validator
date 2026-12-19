"""Unit tests for catalog_validator.py validation and normalization rules."""

import csv
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from catalog_validator import (
    REQUIRED_FIELDS,
    VALID_CATEGORIES,
    clean_price,
    clean_sku,
    clean_title,
    process_catalog,
    validate_url,
)


def _write_catalog_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    with open(path, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, mode="r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _valid_row(**overrides: str) -> dict[str, str]:
    row = {
        "sku": "ch-1001",
        "title": "Mid-Century Velvet Armchair",
        "category": "furniture",
        "price": "$1,250.00",
        "quantity": "4",
        "image_url": "https://images.example.com/products/armchair1.jpg",
    }
    row.update(overrides)
    return row


class TestConstants:
    def test_required_fields(self) -> None:
        assert REQUIRED_FIELDS == ["sku", "title", "category", "price", "quantity", "image_url"]

    def test_valid_categories(self) -> None:
        assert VALID_CATEGORIES == {
            "furniture",
            "lighting",
            "decor",
            "rugs",
            "art",
            "tableware",
            "outdoor",
        }


class TestCleanTitle:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("", ""),
            (None, ""),
            ("   \t\n  ", ""),
            ("<div><span></span></div>", ""),
            ("VINTAGE BRASS PENDANT LIGHT", "Vintage Brass Pendant Light"),
            ("  <b>mid-century</b>   modern   chair  ", "Mid-Century Modern Chair"),
            ("hand-blown <em class='x'>glass</em>\tvase", "Hand-Blown Glass Vase"),
        ],
    )
    def test_clean_title_normalizes_text(self, raw: str | None, expected: str) -> None:
        assert clean_title(raw) == expected


class TestCleanPrice:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("", None),
            (None, None),
            ("free", None),
            ("N/A", None),
            ("12.34.56", None),
            ("$ 1,250.00", 1250.0),
            ("USD 45", 45.0),
            ("€99.95", 99.95),
            ("19.994", 19.99),
            ("19.996", 20.0),
            ("0", 0.0),
            ("$0.00", 0.0),
        ],
    )
    def test_clean_price_parses_and_rejects(self, raw: str | None, expected: float | None) -> None:
        assert clean_price(raw) == expected


class TestCleanSku:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("", ""),
            (None, ""),
            ("   ", ""),
            ("ch-1002", "CH-1002"),
            ("  sku-99  ", "SKU-99"),
            ("ab_12!@#$-cd", "AB12-CD"),
            ("@@@###", ""),
        ],
    )
    def test_clean_sku_standardizes_format(self, raw: str | None, expected: str) -> None:
        assert clean_sku(raw) == expected


class TestValidateUrl:
    @pytest.mark.parametrize(
        "url",
        [
            "https://images.example.com/products/armchair1.jpg",
            "http://images.example.com/products/pendant.png",
            "https://cdn.example.com/rugs/wool.webp",
            "https://cdn.example.com/IMG_01.JPEG",
            "https://images.example.com/item.jpg?width=800&quality=90",
        ],
    )
    def test_valid_image_urls(self, url: str) -> None:
        assert validate_url(url) is True

    @pytest.mark.parametrize(
        "url",
        [
            "",
            None,
            "invalid-url-path",
            "ftp://images.example.com/armchair.jpg",
            "file:///tmp/armchair.jpg",
            "https://images.example.com/armchair.gif",
            "https://images.example.com/armchair.svg",
            "https://images.example.com/armchair",
            "https://",
            "https://images.example.com/my chair.jpg",
        ],
    )
    def test_invalid_image_urls(self, url: str | None) -> None:
        assert validate_url(url) is False


class TestProcessCatalog:
    def test_missing_input_file_does_not_create_outputs(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        missing_input = tmp_path / "does_not_exist.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        process_catalog(str(missing_input), str(clean_out), str(err_out))

        captured = capsys.readouterr()
        assert "does not exist" in captured.out
        assert not clean_out.exists()
        assert not err_out.exists()

    def test_valid_row_normalization_and_header_trimming(self, tmp_path: Path) -> None:
        input_csv = tmp_path / "input.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        _write_catalog_csv(
            input_csv,
            [" SKU ", " Title ", " CATEGORY ", " Price ", " Quantity ", " Image_Url "],
            [
                {
                    " SKU ": "  ch-2001! ",
                    " Title ": "<b>oak</b>   dining   chair",
                    " CATEGORY ": " Furniture ",
                    " Price ": "USD 249.5",
                    " Quantity ": "10",
                    " Image_Url ": "  https://cdn.example.com/chair.png  ",
                }
            ],
        )

        process_catalog(str(input_csv), str(clean_out), str(err_out))

        cleaned = _read_csv(clean_out)
        errors = _read_csv(err_out)
        assert errors == []
        assert cleaned == [
            {
                "sku": "CH-2001",
                "title": "Oak Dining Chair",
                "category": "furniture",
                "price": "249.50",
                "quantity": "10",
                "image_url": "https://cdn.example.com/chair.png",
            }
        ]

    def test_duplicate_sku_detected_after_normalization(self, tmp_path: Path) -> None:
        input_csv = tmp_path / "input.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        _write_catalog_csv(
            input_csv,
            REQUIRED_FIELDS,
            [
                _valid_row(sku="CH-1001"),
                _valid_row(sku=" ch-1001 ", title="Duplicate Chair Variant"),
            ],
        )

        process_catalog(str(input_csv), str(clean_out), str(err_out))

        cleaned = _read_csv(clean_out)
        errors = _read_csv(err_out)
        assert len(cleaned) == 1
        assert len(errors) == 1
        assert errors[0]["row_number"] == "3"
        assert "Duplicate SKU 'CH-1001' detected" in errors[0]["reasons"]

    @pytest.mark.parametrize(
        ("overrides", "expected_reason"),
        [
            ({"sku": ""}, "Missing or invalid SKU format"),
            ({"sku": "@@@"}, "Missing or invalid SKU format"),
            ({"title": ""}, "Missing product title"),
            ({"title": "<i></i>"}, "Missing product title"),
            ({"title": "Lamp"}, "Title too short (< 5 chars)"),
            ({"category": ""}, "Missing category"),
            ({"category": "electronics"}, "Invalid category 'electronics'"),
            ({"price": ""}, "Invalid price value ''"),
            ({"price": "N/A"}, "Invalid price value 'N/A'"),
            ({"price": "$0.00"}, "Invalid price value '$0.00'"),
            ({"quantity": ""}, "Invalid quantity ''"),
            ({"quantity": "many"}, "Invalid quantity 'many'"),
            ({"image_url": "ftp://example.com/img.jpg"}, "Invalid or missing image URL"),
        ],
    )
    def test_individual_validation_errors(
        self, tmp_path: Path, overrides: dict[str, str], expected_reason: str
    ) -> None:
        input_csv = tmp_path / "input.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        _write_catalog_csv(input_csv, REQUIRED_FIELDS, [_valid_row(**overrides)])

        process_catalog(str(input_csv), str(clean_out), str(err_out))

        cleaned = _read_csv(clean_out)
        errors = _read_csv(err_out)
        assert cleaned == []
        assert len(errors) == 1
        assert errors[0]["row_number"] == "2"
        assert expected_reason in errors[0]["reasons"]

    def test_title_minimum_length_boundary_passes(self, tmp_path: Path) -> None:
        input_csv = tmp_path / "input.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        _write_catalog_csv(input_csv, REQUIRED_FIELDS, [_valid_row(title="Table")])

        process_catalog(str(input_csv), str(clean_out), str(err_out))

        assert len(_read_csv(clean_out)) == 1
        assert _read_csv(err_out) == []

    def test_multiple_errors_aggregated_on_single_row(self, tmp_path: Path) -> None:
        input_csv = tmp_path / "input.csv"
        clean_out = tmp_path / "clean.csv"
        err_out = tmp_path / "errors.csv"

        _write_catalog_csv(
            input_csv,
            REQUIRED_FIELDS,
            [
                {
                    "sku": "",
                    "title": "Rug",
                    "category": "apparel",
                    "price": "0",
                    "quantity": "abc",
                    "image_url": "not-a-url",
                }
            ],
        )

        process_catalog(str(input_csv), str(clean_out), str(err_out))

        errors = _read_csv(err_out)
        assert len(errors) == 1
        reasons = errors[0]["reasons"]
        assert "Missing or invalid SKU format" in reasons
        assert "Title too short (< 5 chars)" in reasons
        assert "Invalid category 'apparel'" in reasons
        assert "Invalid price value '0'" in reasons
        assert "Invalid quantity 'abc'" in reasons
        assert "Invalid or missing image URL" in reasons
        assert "; " in reasons

    def test_sample_raw_vendor_catalog_end_to_end(self, tmp_path: Path) -> None:
        sample_input = REPO_ROOT / "raw_vendor_catalog.csv"
        clean_out = tmp_path / "clean_catalog_export.csv"
        err_out = tmp_path / "validation_error_report.csv"

        process_catalog(str(sample_input), str(clean_out), str(err_out))

        cleaned = _read_csv(clean_out)
        errors = _read_csv(err_out)
        assert len(cleaned) == 6
        assert len(errors) == 6
        assert {row["sku"] for row in cleaned} == {
            "CH-1002",
            "CH-1003",
            "CH-1007",
            "CH-1009",
            "CH-1010",
            "CH-1011",
        }
