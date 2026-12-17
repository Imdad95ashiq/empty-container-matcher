"""Daily empty-container matcher.

1. Loads containers, vendors and requests from CSV into SQLite
2. Finds which empty container can serve which vendor request (SQL)
3. Gives every container to at most one request (first come, first served)
4. Writes an Excel report and one email per vendor

Usage:
    python src/matcher.py --date 2026-12-15            # writes report + .eml files
    python src/matcher.py --date 2026-12-15 --send     # also sends the emails via SMTP
"""
import argparse
import os
import smtplib
import sqlite3
from datetime import date
from email.message import EmailMessage
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SQL = ROOT / "sql"
OUTPUT = ROOT / "output"

# Assumed cost of one empty truck move (depot return or depot pickup), in EUR.
# Change it to your own number; it is only used for the savings estimate.
COST_PER_EMPTY_MOVE = 150


def load_database():
    con = sqlite3.connect(":memory:")
    con.executescript((SQL / "schema.sql").read_text())
    for table in ["containers", "vendors", "requests"]:
        df = pd.read_csv(DATA / f"{table}.csv")
        df.to_sql(table, con, if_exists="append", index=False)
    return con


def find_candidates(con, run_date):
    sql = (SQL / "candidates.sql").read_text()
    return pd.read_sql_query(sql, con, params={"run_date": run_date})


def assign(candidates):
    """Each request gets the earliest free container; each container is used once."""
    used, rows = set(), []
    for request_id, group in candidates.groupby("request_id", sort=False):
        free = group[~group["container_no"].isin(used)]
        if not free.empty:
            best = free.iloc[0]
            used.add(best["container_no"])
            rows.append(best)
    return pd.DataFrame(rows).reset_index(drop=True)


def available_per_city(con, matches, run_date):
    """Empty containers that are still free, so vendors can see what is coming up."""
    df = pd.read_sql_query(
        "SELECT container_no, type, city, empty_date FROM containers "
        "WHERE empty_date >= ? ORDER BY city, empty_date", con, params=[run_date])
    return df[~df["container_no"].isin(set(matches.get("container_no", [])))]


def build_email(vendor, vendor_matches, free_in_city, run_date):
    msg = EmailMessage()
    msg["Subject"] = f"Container update {run_date}: {len(vendor_matches)} container(s) for you"
    msg["To"] = vendor["email"]
    msg["From"] = os.environ.get("SMTP_FROM", "container-desk@example.com")

    lines = [f"Hello {vendor['name']},", ""]
    if vendor_matches.empty:
        lines.append("We have no container for your open requests yet.")
    else:
        lines.append("These empty containers are reserved for your requests:")
        for _, m in vendor_matches.iterrows():
            lines.append(f"  - {m['container_no']} ({m['type']}), empty in {m['city']} "
                         f"on {m['empty_date']}, request {m['request_id']}")
    lines += ["", f"Other empty containers coming up in {vendor['city']}:"]
    if free_in_city.empty:
        lines.append("  none at the moment")
    else:
        for _, c in free_in_city.iterrows():
            lines.append(f"  - {c['container_no']} ({c['type']}), empty on {c['empty_date']}")
    lines += ["", "Reply to this email to book one of them.", "", "Container Desk"]
    msg.set_content("\n".join(lines))
    return msg


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=date.today().isoformat(), help="run date, YYYY-MM-DD")
    parser.add_argument("--send", action="store_true", help="send emails via SMTP (see README)")
    args = parser.parse_args()

    con = load_database()
    candidates = find_candidates(con, args.date)
    matches = assign(candidates)
    free = available_per_city(con, matches, args.date)
    vendors = pd.read_sql_query("SELECT * FROM vendors", con)

    out = OUTPUT / args.date
    (out / "emails").mkdir(parents=True, exist_ok=True)

    open_requests = pd.read_sql_query(
        "SELECT * FROM requests WHERE latest_date >= ?", con, params=[args.date])
    unmatched = open_requests[~open_requests["request_id"].isin(set(matches.get("request_id", [])))]

    with pd.ExcelWriter(out / "container_report.xlsx") as xl:
        matches.to_excel(xl, sheet_name="Matches", index=False)
        unmatched.to_excel(xl, sheet_name="Open requests", index=False)
        free.to_excel(xl, sheet_name="Free empties", index=False)

    smtp = None
    if args.send:
        smtp = smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", 587)))
        smtp.starttls()
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])

    for _, vendor in vendors.iterrows():
        vendor_matches = matches[matches["vendor_id"] == vendor["vendor_id"]] if not matches.empty else matches
        msg = build_email(vendor, vendor_matches, free[free["city"] == vendor["city"]], args.date)
        (out / "emails" / f"{vendor['vendor_id']}.eml").write_bytes(bytes(msg))
        if smtp:
            smtp.send_message(msg)
    if smtp:
        smtp.quit()

    saved_moves = 2 * len(matches)  # no empty return to the depot, no empty pickup from it
    print(f"Run date:            {args.date}")
    print(f"Open requests:       {len(open_requests)}")
    print(f"Matched:             {len(matches)}")
    print(f"Empty moves avoided: {saved_moves} (about EUR {saved_moves * COST_PER_EMPTY_MOVE:,})")
    print(f"Report:              {out / 'container_report.xlsx'}")


if __name__ == "__main__":
    main()
