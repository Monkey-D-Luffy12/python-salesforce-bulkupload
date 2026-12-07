# LESSON 3 - read Salesforce data from Python (safe: read-only)
# Run it from the migration folder:  python learn\lesson3_salesforce_read.py
import os
import sys

if "__file__" in globals():   # running the whole file (not line-by-line with Shift+Enter)
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # so we can import sf_connect
from sf_connect import get_sf

sf = get_sf()          # the login from sf_connect.py (borrows the sf CLI session)

# ---------------------------------------------------------------
# 1. SOQL query. Apex:  List<Account> accs = [SELECT Id, Name FROM Account LIMIT 5];
# ---------------------------------------------------------------
result = sf.query("SELECT Id, Name, Industry FROM Account ORDER BY Name LIMIT 5")

print("totalSize:", result["totalSize"])     # result is a dict
records = result["records"]                  # a list of dicts
for acc in records:
    # each acc is a dict; blank fields come back as None
    print(f"{acc['Id']}  {acc['Name']:<35} Industry={acc['Industry']}")

# Look at ONE raw record to see its exact shape
print("\nRaw record:", records[0])

# ---------------------------------------------------------------
# 2. Parent fields (dot notation) and child subqueries
# ---------------------------------------------------------------
contacts = sf.query("SELECT FirstName, LastName, Account.Name FROM Contact LIMIT 3")["records"]
for c in contacts:
    account_name = c["Account"]["Name"] if c["Account"] else "(no account)"
    print(f"{c['FirstName']} {c['LastName']} works at {account_name}")

# ---------------------------------------------------------------
# 3. Aggregate / count
# ---------------------------------------------------------------
print("\nAccounts:", sf.query("SELECT COUNT() FROM Account")["totalSize"])
print("Matters :", sf.query("SELECT COUNT() FROM Matter__c")["totalSize"])

# ---------------------------------------------------------------
# 4. describe() = Schema.describeSObjects in Apex
# ---------------------------------------------------------------
fields = sf.Matter__c.describe()["fields"]
print("\nMatter__c fields:")
for f in fields:
    if f["custom"]:
        print(f"  {f['name']:<20} {f['type']:<10} externalId={f['externalId']}")

# ===============================================================
# EXERCISES
#  a) Change the first query to only Accounts whose Name starts with 'A'
#     (SOQL: WHERE Name LIKE 'A%')
#  b) Print the Payment__c fields the same way as Matter__c
#  c) Query: SELECT Name, (SELECT LastName FROM Contacts) FROM Account LIMIT 3
#     and print each account with its contacts
#     (hint: acc["Contacts"] is None or a dict with "records")
# ===============================================================
