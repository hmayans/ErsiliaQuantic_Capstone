import os
import csv
import argparse
import logging
import re
from datetime import datetime, timezone
from pyairtable import Api

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

EXCLUDE_TABLE_SLUGS = {"news", "videos"}

def read_table_list(csv_path):
    tables = []
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            base_id = (row.get("base_id") or row.get("base") or "").strip()
            table_id = (row.get("table_id") or row.get("table") or "").strip()
            # prefer human-readable 'table' column (or 'table_name' / 'name')
            table_name = (row.get("table") or row.get("table_name") or row.get("name") or "").strip()
            filename = (row.get("filename") or "").strip()
            if not base_id or not table_id:
                logging.warning("Skipping row without base_id or table_id: %s", row)
                continue
            tables.append({"base_id": base_id, "table_id": table_id, "table_name": table_name, "filename": filename})
    return tables


def fetch_all_records(api, base_id, table_id):
    table = api.table(base_id, table_id)
    # pyairtable's .all() handles pagination
    return table.all()


def records_to_rows(records):
    # Flatten fields; include record id as 'airtable_id'
    all_keys = set()
    for r in records:
        fields = r.get("fields", {})
        all_keys.update(fields.keys())
    header = ["airtable_id"] + sorted(all_keys)
    rows = []
    for r in records:
        row = {"airtable_id": r.get("id", "")}
        fields = r.get("fields", {})
        for k in all_keys:
            row[k] = fields.get(k, "")
        rows.append(row)
    return header, rows


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=header)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def slugify(value: str) -> str:
    """Create a filesystem-friendly slug from value."""
    if not value:
        return ""
    value = value.strip().lower()
    # replace non-alphanumeric with hyphens
    value = re.sub(r"[^\w]+", "-", value)
    # collapse multiple hyphens
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def ensure_csv_extension(name: str) -> str:
    if not name.lower().endswith(".csv"):
        return f"{name}.csv"
    return name


def main():
    parser = argparse.ArgumentParser(description="Fetch Airtable tables to CSV files")
    parser.add_argument("--api-key", "-k", required=False, help="Airtable API key (or set AIRTABLE_API_KEY)")
    parser.add_argument("--tables-file", "-t", required=True, help="CSV file listing base_id,table_id,optional filename")
    parser.add_argument("--out-dir", "-o", required=True, help="Output directory for CSV files")
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("AIRTABLE_API_KEY")
    if not api_key:
        parser.error("Airtable API key required via --api-key or AIRTABLE_API_KEY env var")

    tables = read_table_list(args.tables_file)
    if not tables:
        logging.error("No tables found in %s", args.tables_file)
        return

    api = Api(api_key)

    for t in tables:
        base_id = t["base_id"]
        table_id = t["table_id"]
        table_name = t.get("table_name", "")
        provided_filename = t["filename"]

        if slugify(table_name) in EXCLUDE_TABLE_SLUGS:
            logging.info("Skipping excluded table: %s", table_name or table_id)
            continue

        if provided_filename:
            filename = ensure_csv_extension(provided_filename)
        else:
            # short timestamp + slugified table name (or slugified table_id)
            ts = datetime.now(timezone.utc).strftime("%Y%m%d")
            safe_name = slugify(table_name) or slugify(table_id)
            filename = f"{safe_name}_{ts}.csv"

        out_path = os.path.join(args.out_dir, filename)
        logging.info("Fetching base=%s table=%s -> %s", base_id, table_id, out_path)
        try:
            records = fetch_all_records(api, base_id, table_id)
            header, rows = records_to_rows(records)
            write_csv(out_path, header, rows)
            logging.info("Wrote %d records to %s", len(rows), out_path)
        except Exception as e:
            logging.error("Failed to fetch/write %s/%s: %s", base_id, table_id, e)


if __name__ == "__main__":
    main()