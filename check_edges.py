"""Verify order grain, promised calendar day, customer dedup and explicit exclusion."""
from pathlib import Path
import sqlite3

root = Path(__file__).parent
db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE orders(order_id,customer_id,order_status,order_purchase_timestamp,order_delivered_customer_date,order_estimated_delivery_date);
CREATE TABLE customers(customer_id,customer_unique_id,customer_state);
CREATE TABLE items(order_id,order_item_id,seller_id);
INSERT INTO orders VALUES
 ('a','1','delivered','2018-01-01','2018-01-06','2018-01-05'),
 ('b','2','delivered','2018-01-01','2018-01-05 18:00','2018-01-05'),
 ('c','3','delivered','2018-01-01','2018-01-12','2018-01-05'),
 ('d','4','delivered','2018-01-01',NULL,'2018-01-05');
INSERT INTO customers VALUES('1','X','SP'),('2','Y','SP'),('3','X','SP'),('4','Z','SP');
INSERT INTO items VALUES('a',1,'s1'),('a',2,'s2'),('a',3,'s1'),('b',1,'s1'),('c',1,'s1');
""")
db.executescript((root/"model.sql").read_text(encoding="utf-8"))
row=db.execute((root/"rollup.sql").read_text(encoding="utf-8")).fetchone()
assert row==('SP',3,2,1,8,1,1,1),row
assert db.execute("SELECT scope FROM fact WHERE order_id='d'").fetchone()==('missing_date',)
print("OK: calendar promise, multi-item join, multi-seller order, buyer dedup, missing date")
