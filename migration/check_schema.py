"""Step 2 check: confirm the migration fields exist and are visible to the loading user."""
from sf_connect import get_sf

sf = get_sf()
EXPECTED_PARENT = {"Matter__c": ("Account__c", "Account"), "Payment__c": ("Matter__c", "Matter__c")}
ok = True

for obj in ["Account", "Contact", "Matter__c", "Payment__c"]:
    fields = {f["name"]: f for f in getattr(sf, obj).describe()["fields"]}

    lid = fields.get("Legacy_Id__c")
    lb = fields.get("Load_Batch__c")
    lid_ok = bool(lid and lid["externalId"] and lid["unique"] and lid["createable"])
    lb_ok = bool(lb and lb["createable"])
    line = f"{obj:<11} Legacy_Id__c ext/unique: {'OK' if lid_ok else 'MISSING'} | Load_Batch__c: {'OK' if lb_ok else 'MISSING'}"

    if obj in EXPECTED_PARENT:
        fname, target = EXPECTED_PARENT[obj]
        p = fields.get(fname)
        p_ok = bool(p and target in p["referenceTo"] and not p["nillable"])
        line += f" | {fname} -> {target} (master-detail): {'OK' if p_ok else 'MISSING'}"
        lid_ok = lid_ok and p_ok

    print(line)
    ok = ok and lid_ok and lb_ok

print("\nSchema ready for loading." if ok else "\nSchema problems found - see above.")
