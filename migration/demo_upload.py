"""Demo: upload the small hand-editable CSVs in demo_upload/ to Salesforce.

  python demo_upload.py            upload (upsert) all 4 files, parents first
  python demo_upload.py --cleanup  delete everything this demo loaded, children first

How a CSV becomes Salesforce records:
  - Legacy_Id__c                 -> the upsert key (insert if new, update if it exists)
  - Account.Legacy_Id__c         -> "link this Contact to the Account with that Legacy Id"
  - Account__r.Legacy_Id__c      -> same idea for the Matter -> Account master-detail
  - blank cell                   -> field is left out (not changed)
Every row is tagged with Load_Batch__c = DEMO-UPLOAD.
"""
import os
import sys

import pandas as pd
from simple_salesforce.exceptions import SalesforceError

from sf_connect import get_sf

BATCH = "DEMO-UPLOAD"
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo_upload")
# Load order matters: a child can only point to a parent that already exists.
FILES = [
    ("Account", "1_clients.csv"),
    ("Contact", "2_contacts.csv"),
    ("Matter__c", "3_matters.csv"),
    ("Payment__c", "4_payments.csv"),
]

sf = get_sf()
print(f"Connected to {sf.sf_instance}\n")


def cleanup():
    # Children first: deleting a parent first would cascade-delete its master-detail children.
    for obj, _ in reversed(FILES):
        rows = sf.query_all(f"SELECT Id FROM {obj} WHERE Load_Batch__c = '{BATCH}'")["records"]
        for r in rows:
            getattr(sf, obj).delete(r["Id"])
        print(f"Deleted {len(rows):>2} {obj}")


def row_to_record(row):
    """Turn one CSV row (a dict of column -> text) into a Salesforce record dict."""
    record = {"Load_Batch__c": BATCH}
    for column, value in row.items():
        if column == "Legacy_Id__c" or value.strip() == "":
            continue                                   # key goes in the URL; blanks are skipped
        if "." in column:                              # e.g. "Account__r.Legacy_Id__c"
            relationship, ext_field = column.split(".")
            record[relationship] = {ext_field: value.strip()}
        else:
            record[column] = value.strip()
    return record


def upload():
    totals = {"created": 0, "updated": 0, "failed": 0}
    for obj, file_name in FILES:
        # dtype=str + keep_default_na=False: read every cell as text, blanks stay ""
        df = pd.read_csv(os.path.join(FOLDER, file_name), dtype=str,
                         keep_default_na=False, encoding="utf-8")
        print(f"== {obj}  ({file_name}, {len(df)} rows) ==")
        for row in df.to_dict(orient="records"):
            legacy_id = row["Legacy_Id__c"]
            try:
                code = getattr(sf, obj).upsert(f"Legacy_Id__c/{legacy_id}", row_to_record(row))
                result = "created" if code == 201 else "updated"
                print(f"   {legacy_id:<11} {result}")
            except SalesforceError as e:
                result = "failed"
                err = e.content[0] if isinstance(e.content, list) else {"errorCode": "", "message": str(e.content)}
                print(f"   {legacy_id:<11} FAILED  {err['errorCode']}: {err['message']}")
            totals[result] += 1
        print()

    print(f"Summary: {totals['created']} created, {totals['updated']} updated, {totals['failed']} failed")
    print(f"View them: App Launcher -> Legacy Migration -> Accounts -> 'Migrated Clients'")


if "--cleanup" in sys.argv:
    cleanup()
else:
    upload()
