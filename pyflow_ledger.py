import csv
import json
import sqlite3
import statistics


def clean_csv_data(filepath):
    cleaned = []
    seen_ids = set()

    with open(filepath, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                tx_id = row["tx_id"].strip()
                day = int(row["day_index"])
                cust = row["customer_id"].strip()
                cat = row["category"].strip()
                amount = float(row["amount"])

                if not tx_id or not cust or not cat:
                    continue
                if tx_id in seen_ids or day <= 0 or amount <= 0:
                    continue

                seen_ids.add(tx_id)
                cleaned.append((tx_id, day, cust, cat, amount))
            except (ValueError, KeyError, AttributeError):
                continue

    return cleaned


def build_database(records):
    conn = sqlite3.connect("ledger.db")
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")

    cur.execute("DROP TABLE IF EXISTS transactions")
    cur.execute("DROP TABLE IF EXISTS customers")

    cur.execute("""
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            segment TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE transactions (
            tx_id TEXT PRIMARY KEY,
            day_index INTEGER NOT NULL,
            customer_id TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    # Assign customer segments for the sample dataset
    customer_segments = {}
    for r in records:
        cid = r[2]
        if cid in ("CUST_A", "CUST_D"):
            customer_segments[cid] = "Enterprise"
        else:
            customer_segments[cid] = "SMB"

    for cid, segment in sorted(customer_segments.items()):
        cur.execute("INSERT INTO customers VALUES (?, ?)", (cid, segment))

    cur.executemany("INSERT INTO transactions VALUES (?, ?, ?, ?, ?)", records)
    conn.commit()
    return conn


def linear_regression(x_vals, y_vals):
    # Ordinary Least Squares (OLS) formula: y = mx + b
    mean_x = statistics.mean(x_vals)
    mean_y = statistics.mean(y_vals)

    numerator = 0.0
    denominator = 0.0
    for i in range(len(x_vals)):
        dx = x_vals[i] - mean_x
        dy = y_vals[i] - mean_y
        numerator += dx * dy
        denominator += dx * dx

    slope_m = numerator / denominator if denominator != 0 else 0.0
    intercept_b = mean_y - (slope_m * mean_x)
    return round(slope_m, 2), round(intercept_b, 2)


def analyze_and_export(conn):
    cur = conn.cursor()
    cur.execute("""
        SELECT day_index, SUM(amount)
        FROM transactions
        GROUP BY day_index
        ORDER BY day_index
    """)
    daily_totals = cur.fetchall()

    if len(daily_totals) < 2:
        print("Need at least 2 days of data for regression.")
        conn.close()
        return

    days = []
    totals = []
    for row in daily_totals:
        days.append(row[0])
        totals.append(row[1])

    m, b = linear_regression(days, totals)
    next_day = max(days) + 1
    forecast = round((m * next_day) + b, 2)

    cur.execute("""
        SELECT c.segment, COUNT(t.tx_id), ROUND(SUM(t.amount), 2)
        FROM transactions t
        INNER JOIN customers c ON t.customer_id = c.customer_id
        GROUP BY c.segment
        ORDER BY SUM(t.amount) DESC
    """)

    segment_report = []
    for row in cur.fetchall():
        segment_report.append({
            "segment": row[0],
            "tx_count": row[1],
            "total_revenue": row[2]
        })

    report = {
        "segment_performance_join": segment_report,
        "regression_forecast": {
            "equation": f"y = {m}x + {b}",
            "next_day": next_day,
            "predicted_revenue": forecast
        }
    }

    with open("ledger_report.json", mode="w", encoding="utf-8") as out:
        json.dump(report, out, indent=4)

    conn.close()
    print(f"Analysis finished. Predicted revenue for day {next_day}: {forecast}")
    print("Saved ledger.db and ledger_report.json")


if __name__ == "__main__":
    valid_data = clean_csv_data("transactions.csv")
    db_conn = build_database(valid_data)
    analyze_and_export(db_conn)