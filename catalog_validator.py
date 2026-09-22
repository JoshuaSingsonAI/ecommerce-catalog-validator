"""
E-Commerce Bulk Catalog Validator & Normalizer
Author: Joshua Jade Singson
Description: Automates ingestion, schema validation, attribute cleaning,
and error reporting for large-scale multi-vendor e-commerce catalogs.
"""

import csv
import re
import sys
from pathlib import Path

REQUIRED_FIELDS = ['sku', 'title', 'category', 'price', 'quantity', 'image_url']

VALID_CATEGORIES = {
    'furniture', 'lighting', 'decor', 'rugs', 'art', 'tableware', 'outdoor'
}

def clean_title(title: str) -> str:
    """Normalizes whitespace and formats title to Title Case."""
    if not title:
        return ""
    cleaned = re.sub(r'<[^>]+>', '', title)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return cleaned.title()

def clean_price(price_str: str) -> float | None:
    """Extracts float price from strings like '$ 1,250.00' or 'USD 45'."""
    if not price_str:
        return None
    cleaned = re.sub(r'[^\d.]', '', price_str)
    try:
        val = float(cleaned)
        return round(val, 2) if val >= 0 else None
    except ValueError:
        return None

def clean_sku(sku: str) -> str:
    """Standardizes SKU format: uppercase, alphanumeric with hyphens only."""
    if not sku:
        return ""
    return re.sub(r'[^A-Za-z0-9\-]', '', sku.strip().upper())

def validate_url(url: str) -> bool:
    """Validates secure image URLs ending in standard formats."""
    if not url:
        return False
    return bool(re.match(r'^https?://[^\s/$.?#].[^\s]*\.(jpg|jpeg|png|webp)(\?.*)?$', url, re.I))

def process_catalog(input_csv: str, output_cleaned_csv: str, output_errors_csv: str):
    input_path = Path(input_csv)
    if not input_path.exists():
        print(f"Error: {input_csv} does not exist.")
        return

    cleaned_rows = []
    error_rows = []
    seen_skus = set()

    with open(input_path, mode='r', encoding='utf-8', errors='replace') as infile:
        reader = csv.DictReader(infile)
        fieldnames = [f.strip().lower() for f in (reader.fieldnames or [])]
        reader.fieldnames = fieldnames

        for row_idx, row in enumerate(reader, start=2):
            sku_raw = row.get('sku', '')
            title_raw = row.get('title', '')
            cat_raw = row.get('category', '')
            price_raw = row.get('price', '')
            qty_raw = row.get('quantity', '')
            img_raw = row.get('image_url', '')

            errors = []

            # 1. SKU validation
            sku_clean = clean_sku(sku_raw)
            if not sku_clean:
                errors.append("Missing or invalid SKU format")
            elif sku_clean in seen_skus:
                errors.append(f"Duplicate SKU '{sku_clean}' detected")
            else:
                seen_skus.add(sku_clean)

            # 2. Title validation
            title_clean = clean_title(title_raw)
            if not title_clean:
                errors.append("Missing product title")
            elif len(title_clean) < 5:
                errors.append("Title too short (< 5 chars)")

            # 3. Category validation
            cat_clean = cat_raw.strip().lower()
            if not cat_clean:
                errors.append("Missing category")
            elif cat_clean not in VALID_CATEGORIES:
                errors.append(f"Invalid category '{cat_clean}'. Allowed: {', '.join(sorted(VALID_CATEGORIES))}")

            # 4. Price validation
            price_clean = clean_price(price_raw)
            if price_clean is None or price_clean <= 0:
                errors.append(f"Invalid price value '{price_raw}'")

            # 5. Quantity validation
            try:
                qty_clean = int(re.sub(r'[^\d]', '', qty_raw))
            except (ValueError, TypeError):
                qty_clean = None
                errors.append(f"Invalid quantity '{qty_raw}'")

            # 6. Image URL validation
            img_clean = img_raw.strip()
            if not validate_url(img_clean):
                errors.append(f"Invalid or missing image URL: '{img_clean}'")

            if errors:
                error_rows.append({
                    'row_number': row_idx,
                    'sku': sku_raw,
                    'title': title_raw,
                    'reasons': "; ".join(errors)
                })
            else:
                cleaned_rows.append({
                    'sku': sku_clean,
                    'title': title_clean,
                    'category': cat_clean,
                    'price': f"{price_clean:.2f}",
                    'quantity': qty_clean,
                    'image_url': img_clean
                })

    with open(output_cleaned_csv, mode='w', encoding='utf-8', newline='') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=REQUIRED_FIELDS)
        writer.writeheader()
        writer.writerows(cleaned_rows)

    with open(output_errors_csv, mode='w', encoding='utf-8', newline='') as f_err:
        writer = csv.DictWriter(f_err, fieldnames=['row_number', 'sku', 'title', 'reasons'])
        writer.writeheader()
        writer.writerows(error_rows)

    total = len(cleaned_rows) + len(error_rows)
    print(f"--- Processing Complete ---")
    print(f"Total Rows Ingested: {total}")
    print(f"Cleaned & Validated: {len(cleaned_rows)} ({len(cleaned_rows)/total*100:.1f}%) -> {output_cleaned_csv}")
    print(f"Flagged for Review: {len(error_rows)} ({len(error_rows)/total*100:.1f}%) -> {output_errors_csv}")

if __name__ == '__main__':
    script_dir = Path(__file__).parent
    input_file = script_dir / "raw_vendor_catalog.csv"
    clean_file = script_dir / "clean_catalog_export.csv"
    error_file = script_dir / "validation_error_report.csv"
    process_catalog(str(input_file), str(clean_file), str(error_file))
