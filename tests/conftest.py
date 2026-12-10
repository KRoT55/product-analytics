"""Tiny synthetic Olist-shaped CSVs (tests only) with a known spike and known repeat buyers."""
import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def raw_dir(tmp_path):
    rng = np.random.default_rng(0)
    orders, items, customers, reviews = [], [], [], []
    oid = 0
    for month in pd.date_range("2017-01-01", "2018-08-01", freq="MS"):
        n = 100 + (month.month * 3)
        days = rng.integers(0, 27, n)
        if month == pd.Timestamp("2017-11-01"):
            days = np.r_[days, np.full(400, 23)]            # Black-Friday-like spike on the 24th
        for d in days:
            oid += 1
            cid = f"c{oid}"
            uid = f"u{oid if oid % 20 else oid // 20}"        # every 20th order is a repeat buyer
            ts = month + pd.Timedelta(days=int(d), hours=10)
            late = oid % 10 == 0
            orders.append({"order_id": f"o{oid}", "customer_id": cid, "order_status": "delivered",
                           "order_purchase_timestamp": ts, "order_approved_at": ts,
                           "order_delivered_carrier_date": ts + pd.Timedelta(days=2),
                           "order_delivered_customer_date": ts + pd.Timedelta(days=12 if late else 5),
                           "order_estimated_delivery_date": ts + pd.Timedelta(days=8)})
            items.append({"order_id": f"o{oid}", "order_item_id": 1, "product_id": f"p{oid % 5}",
                          "seller_id": "s1", "shipping_limit_date": ts, "price": 100.0, "freight_value": 10.0})
            customers.append({"customer_id": cid, "customer_unique_id": uid, "customer_zip_code_prefix": 1,
                              "customer_city": "x", "customer_state": "SP" if oid % 2 else "RJ"})
            reviews.append({"review_id": f"r{oid}", "order_id": f"o{oid}", "review_score": 2 if late else 5})
    pd.DataFrame(orders).to_csv(tmp_path / "olist_orders_dataset.csv", index=False)
    pd.DataFrame(items).to_csv(tmp_path / "olist_order_items_dataset.csv", index=False)
    pd.DataFrame(customers).to_csv(tmp_path / "olist_customers_dataset.csv", index=False)
    pd.DataFrame(reviews).to_csv(tmp_path / "olist_order_reviews_dataset.csv", index=False)
    pd.DataFrame({"product_id": [f"p{i}" for i in range(5)],
                  "product_category_name": ["cama", "moveis", "info", "rel", "jard"]}).to_csv(
        tmp_path / "olist_products_dataset.csv", index=False)
    pd.DataFrame({"product_category_name": ["cama", "moveis"],
                  "product_category_name_english": ["bed_bath_table", "furniture_decor"]}).to_csv(
        tmp_path / "product_category_name_translation.csv", index=False)
    return tmp_path
