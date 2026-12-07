"""Demo: prove Python <-> Salesforce works end to end.

  python demo_roundtrip.py            create/update 1 Client, 1 Matter, 1 Payment and read them back
  python demo_roundtrip.py --cleanup  delete the demo records (children first)

Every call below is a normal HTTPS request to the Salesforce REST API,
sent with the access token that sf_connect.py borrowed from the Salesforce CLI.
"""
import sys

from sf_connect import get_sf

BATCH = "DEMO-ROUNDTRIP"
sf = get_sf()
base = f"https://{sf.sf_instance}"
print(f"1. Logged in  -> {base}  (REST API v{sf.sf_version})")

if "--cleanup" in sys.argv:
    # Children first, because Payment and Matter are master-detail children.
    for obj in ["Payment__c", "Matter__c", "Account"]:
        rows = sf.query(f"SELECT Id FROM {obj} WHERE Load_Batch__c = '{BATCH}'")["records"]
        for r in rows:
            getattr(sf, obj).delete(r["Id"])
        print(f"   deleted {len(rows)} {obj}")
    sys.exit(0)

# 2. Upsert the parent by External ID: PATCH /sobjects/Account/Legacy_Id__c/DEMO-C-001
status = sf.Account.upsert("Legacy_Id__c/DEMO-C-001", {
    "Name": "Demo Client – José Müller Ltd",
    "Load_Batch__c": BATCH,
})
print(f"2. Account upsert   -> HTTP {status} ({'created' if status == 201 else 'updated'})")

# 3. Child points to its parent by the parent's Legacy Id, not a Salesforce Id.
status = sf.Matter__c.upsert("Legacy_Id__c/DEMO-M-001", {
    "Name": "Demo Matter – Contract dispute",
    "Account__r": {"Legacy_Id__c": "DEMO-C-001"},
    "Status__c": "Open",
    "Open_Date__c": "2026-12-01",
    "Practice_Area__c": "Commercial",
    "Load_Batch__c": BATCH,
})
print(f"3. Matter upsert    -> HTTP {status} ({'created' if status == 201 else 'updated'})")

status = sf.Payment__c.upsert("Legacy_Id__c/DEMO-P-001", {
    "Matter__r": {"Legacy_Id__c": "DEMO-M-001"},
    "Amount__c": 1250.50,
    "Payment_Date__c": "2026-12-05",
    "Payment_Method__c": "Bank Transfer",
    "Load_Batch__c": BATCH,
})
print(f"4. Payment upsert   -> HTTP {status} ({'created' if status == 201 else 'updated'})")

# 5. Read it back with one SOQL query across all three levels.
q = sf.query(f"""
    SELECT Name, Legacy_Id__c, Account__r.Name, Total_Payments__c,
           (SELECT Name, Amount__c, Payment_Method__c FROM Payments__r)
    FROM Matter__c WHERE Legacy_Id__c = 'DEMO-M-001'
""")
m = q["records"][0]
print("5. SOQL read-back:")
print(f"   Client : {m['Account__r']['Name']}")
print(f"   Matter : {m['Name']} ({m['Legacy_Id__c']})  Total Payments = {m['Total_Payments__c']}")
for p in m["Payments__r"]["records"]:
    print(f"   Payment: {p['Name']}  {p['Amount__c']}  {p['Payment_Method__c']}")

acc_id = sf.query("SELECT Id FROM Account WHERE Legacy_Id__c = 'DEMO-C-001'")["records"][0]["Id"]
print(f"\n6. Open in Salesforce: {base}/lightning/r/Account/{acc_id}/view")
print("   Run again: every line says 'updated' (no duplicates). Remove with --cleanup.")
