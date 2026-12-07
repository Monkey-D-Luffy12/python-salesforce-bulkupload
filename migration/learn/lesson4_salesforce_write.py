# LESSON 4 - create, update, upsert and delete from Python
# Run it from the migration folder:  python learn\lesson4_salesforce_write.py
# It cleans up after itself at the end.
import os
import sys

if "__file__" in globals():   # running the whole file (not line-by-line with Shift+Enter)
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sf_connect import get_sf
from simple_salesforce.exceptions import SalesforceMalformedRequest

sf = get_sf()

# 1. INSERT. Apex: Account a = new Account(Name='...'); insert a;
res = sf.Account.create({"Name": "Lesson4 Test Client", "Load_Batch__c": "LESSON4"})
acc_id = res["id"]
print("Created Account", acc_id, "success =", res["success"])

# 2. UPDATE by Id. Apex: a.Phone = '...'; update a;
sf.Account.update(acc_id, {"Phone": "+44 20 1234 5678"})
print("Updated phone:", sf.Account.get(acc_id)["Phone"])

# 3. UPSERT by External Id. Apex: upsert a Account.Legacy_Id__c;
#    First give the record a Legacy Id, then upsert using that Legacy Id.
sf.Account.update(acc_id, {"Legacy_Id__c": "LESSON4-C-1"})
code = sf.Account.upsert("Legacy_Id__c/LESSON4-C-1", {"Name": "Lesson4 Test Client (renamed)"})
print("Upsert HTTP code:", code, "(200 = updated an existing record)")

# 4. A child that finds its parent by the parent's Legacy Id
res = sf.Matter__c.create({
    "Name": "Lesson4 Matter",
    "Account__r": {"Legacy_Id__c": "LESSON4-C-1"},
    "Status__c": "Open",
    "Load_Batch__c": "LESSON4",
})
print("Created Matter", res["id"])

# 5. Errors are Python exceptions. Apex: catch (DmlException e)
try:
    sf.Matter__c.create({
        "Name": "Bad Matter",
        "Account__r": {"Legacy_Id__c": "LESSON4-C-1"},   # orphan!
        "Status__c": "Closed",                              # not a picklist value
    })
except SalesforceMalformedRequest as e:
    print("Salesforce refused it:", e.content[0]["errorCode"], "-", e.content[0]["message"])

# 6. DELETE, children first
for obj in ["Matter__c", "Account"]:
    for r in sf.query(f"SELECT Id FROM {obj} WHERE Load_Batch__c = 'LESSON4'")["records"]:
        getattr(sf, obj).delete(r["Id"])
        print("Deleted", obj, r["Id"])

# ===============================================================
# EXERCISES
#  a) Comment out step 6 (put # in front), run, and find "Lesson4 Test Client"
#     in the Legacy Migration app. Then un-comment and run again to clean up.
#  b) Create a Payment__c under the Matter using "Matter__r": {"Legacy_Id__c": ...}
#     (the Matter needs a Legacy_Id__c first!) and check Total_Payments__c.
#  c) Fix the "Bad Matter" so it succeeds. Which two things did you change?
# ===============================================================
