from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
SQL = ROOT / "sql"
FIGURES = ROOT / "reports" / "figures"
REPORTS = ROOT / "reports"

BEFORE, AFTER = "2017-11-01", "2017-12-01"     # the month pair under investigation
OLIST_REPO = "https://raw.githubusercontent.com/cardonajsebas/olist-data-warehouse/main/datasets"
AB_REPO = "https://raw.githubusercontent.com/FirasBayazed/Udacity-analyse-ab-data/main"
FILES = {  # file -> source URL (Olist: CC BY-NC-SA 4.0; A/B: Udacity course dataset)
    "olist_orders_dataset.csv": f"{OLIST_REPO}/erp/olist_orders_dataset.csv",
    "olist_order_items_dataset.csv": f"{OLIST_REPO}/erp/olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv": f"{OLIST_REPO}/erp/olist_order_payments_dataset.csv",
    "olist_products_dataset.csv": f"{OLIST_REPO}/erp/olist_products_dataset.csv",
    "olist_sellers_dataset.csv": f"{OLIST_REPO}/erp/olist_sellers_dataset.csv",
    "olist_customers_dataset.csv": f"{OLIST_REPO}/crm/olist_customers_dataset.csv",
    "olist_order_reviews_dataset.csv": f"{OLIST_REPO}/crm/olist_order_reviews_dataset.csv",
    "product_category_name_translation.csv":
        "https://raw.githubusercontent.com/rekharchandran/Brazilian-E-Commerce-Public-Dataset-by-Olist/main/Data%20set/product_category_name_translation.csv",
    "ab_data.csv": f"{AB_REPO}/ab_data.csv",
}

for p in (DATA_RAW, FIGURES):
    p.mkdir(parents=True, exist_ok=True)
