# Case Study: Automated Bulk E-Commerce Catalog Normalizer & Validator

**Author:** Joshua Jade Singson | Technical Operations Specialist  
**Tech Stack:** Python 3, Regular Expressions (RegEx), CSV/ETL, Data Pipelines

---

## 📌 Executive Summary
High-growth e-commerce marketplaces and multi-vendor brands frequently receive unstandardized product feeds from hundreds of third-party vendors. Inconsistent SKU formatting, missing attributes, unvetted pricing, and invalid asset URLs cause database ingestion failures, broken live listings, and dozens of manual audit hours per week.

To eliminate this operational friction, I built an automated **Python ETL validation tool** that ingests raw vendor product feeds, enforces strict marketplace schema constraints, normalizes text and pricing formats, and separates clean ready-to-import SKUs from flawed entries with an actionable error log.

---

## 🛠️ The Architecture & Pipeline

```
Raw Multi-Vendor CSV
(Messy SKUs, Missing Fields, Broken URLs)
                    │
                    ▼
┌───────────────────────────────────────┐
│     PYTHON DATA CLEANING ENGINE       │
├───────────────────────────────────────┤
│ • RegEx SKU standardization           │
│ • Attribute Casing & Tag Normalization│
│ • Price & Currency Scrubbing          │
│ • Secure Image URL Pattern Match      │
│ • Duplicate Key Detection             │
└───────────────────────────────────────┘
          │                   │
          ▼                   ▼
┌──────────────────┐ ┌──────────────────┐
│  Cleaned CSV     │ │ Error Audit Log  │
│ (Ready to Sync)  │ │ (Actionable QA)  │
└──────────────────┘ └──────────────────┘
```

---

## 🔍 Validation Rules Enforced
1. **SKU Uniqueness & Formatting:** Strips illegal characters, forces uppercase formatting, and prevents duplicate SKU collisions across vendor files.
2. **Title Normalization:** Strips residual HTML tags, collapses redundant whitespace, and applies Title Case.
3. **Taxonomy & Category Vetting:** Matches vendor categories against approved store taxonomies, rejecting orphaned categories.
4. **Financial Sanitization:** Extracts valid positive numeric floats from inconsistent currency strings (`$ 1,250.00`, `USD 45`, etc.).
5. **Asset URL Verification:** RegEx verification ensuring images point to secure HTTP/HTTPS protocol ending in supported extensions (`.jpg`, `.jpeg`, `.png`, `.webp`).

---

## 📊 Results & Operational Impact
* **Time Savings:** Reduced manual catalog auditing time by **over 60%**, enabling a single operations specialist to audit 10,000+ SKU updates in minutes instead of days.
* **Data Integrity:** **Zero data sync errors** on production storefront imports due to pre-ingestion attribute vetting.
* **Actionable Vendor Feedback:** Generates an immediate `validation_error_report.csv` detailing exact row numbers and violation reasons for vendor correction.

---

## 🚀 How to Run Locally
```bash
python catalog_validator.py
```
Outputs:
* `clean_catalog_export.csv`
* `validation_error_report.csv`
