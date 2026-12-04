"""Build Olist evidence from three source CSVs, or replay bundled sufficient statistics."""
from pathlib import Path
import argparse
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA, OUT = ROOT / "snapshot", ROOT / "results"
FILES = {
    "orders": ("orders", "order_id customer_id order_status order_purchase_timestamp order_delivered_customer_date order_estimated_delivery_date"),
    "customers": ("customers", "customer_id customer_unique_id customer_state"),
    "items": ("order_items", "order_id order_item_id seller_id"),
}

def rebuild(path):
    DATA.mkdir(exist_ok=True)
    with sqlite3.connect(":memory:") as db:
        for table, (stem, fields) in FILES.items():
            df = pd.read_csv(path / f"olist_{stem}_dataset.csv", usecols=fields.split())
            df.to_sql(table, db, index=False)
        db.executescript((ROOT / "model.sql").read_text(encoding="utf-8"))
        def save(name, query):
            pd.read_sql_query(query, db).to_csv(DATA / (name+".csv"), index=False)
        assert db.execute("SELECT (SELECT count(*) FROM orders)=(SELECT count(*) FROM fact)").fetchone()[0]
        save("states", (ROOT / "rollup.sql").read_text(encoding="utf-8"))
        save("monthly", """SELECT month,state,count(*) orders,sum(delta_days>0) late_orders
             FROM fact WHERE scope='eligible' GROUP BY month,state ORDER BY month,state""")
        save("audit", "SELECT scope, count(*) orders FROM fact GROUP BY scope")
        save("inputs", """SELECT (SELECT count(*) FROM orders) orders,
             (SELECT count(*) FROM customers) customers,(SELECT count(*) FROM items) items""")

def report():
    OUT.mkdir(exist_ok=True)
    s = pd.read_csv(DATA/"states.csv")
    m = pd.read_csv(DATA/"monthly.csv")
    audit = pd.read_csv(DATA/"audit.csv").set_index("scope").orders
    assert s.orders.sum()==audit["eligible"]==m.orders.sum()
    assert s.late_orders.sum()==m.late_orders.sum()
    assert audit.sum()==pd.read_csv(DATA/"inputs.csv").orders.iat[0]
    assert (s.affected_buyers<=s.late_orders).all() and (s.late_orders<=s.orders).all()
    s["late_pct"] = 100*s.late_orders/s.orders
    s["mean_days_if_late"] = s.days_overdue/s.late_orders
    s["share_of_late_pct"] = 100*s.late_orders/s.late_orders.sum()
    s.round(3).to_csv(OUT/"priority.csv",index=False)
    m["quarter"] = pd.PeriodIndex(m.month,freq="M").asfreq("Q").astype(str)
    q=m.groupby(["quarter","state"],as_index=False)[["orders","late_orders"]].sum()
    q["volume_rank"]=q.groupby("quarter").late_orders.rank(method="min",ascending=False)
    q.to_csv(OUT/"quarters.csv",index=False)
    top=s.nlargest(7,"late_orders").iloc[::-1]
    fig,axes=plt.subplots(1,2,figsize=(10,4.6),sharey=True,layout="constrained")
    for ax,col,title,color in zip(axes,["late_orders","late_pct"],["Опоздавшие заказы, шт.","Доля опозданий, %"],["#24576a","#bd5a35"]):
        bars=ax.barh(top.state,top[col],color=color,height=.58)
        ax.bar_label(bars,fmt="%.1f" if col=="late_pct" else "%.0f",padding=5)
        ax.set_xlim(0,top[col].max()*1.27)
        ax.set_title(title,loc="left",fontsize=12)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.suptitle("Доставка Olist  /  семь штатов с наибольшим числом опозданий",fontsize=14)
    fig.savefig(OUT/"priority.png",dpi=150)
    plt.close(fig)
    print(s.head(7).round(2).to_string(index=False))
    print(audit, "\nSource totals:",s.orders.sum(),s.late_orders.sum())

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--raw",type=Path,help="Directory with original Olist CSVs")
    args=parser.parse_args()
    if args.raw:
        rebuild(args.raw)
    report()
