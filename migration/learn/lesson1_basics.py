# LESSON 1 - Python basics for an Apex developer
# Run it:  python learn\lesson1_basics.py
# Lines starting with # are comments (like // in Apex).

# ---------------------------------------------------------------
# 1. Variables: no type declaration, no semicolons.
#    Apex:   String name = 'José';   Integer count = 3;
# ---------------------------------------------------------------
name = "José Müller"
count = 3
amount = 1250.50          # Decimal in Apex -> float in Python
is_active = True          # Boolean: True / False (capital letter)
missing = None            # null in Apex -> None in Python

print("Name:", name)
print("Type of amount is", type(amount))

# f-strings: put variables inside {} (like String.format in Apex)
print(f"{name} has {count} matters worth {amount}")

# ---------------------------------------------------------------
# 2. if / elif / else - INDENTATION replaces { } in Python.
#    Every line inside the block must be indented 4 spaces.
# ---------------------------------------------------------------
if amount > 1000:
    print("Large payment")
elif amount > 0:
    print("Small payment")
else:
    print("No payment")

if missing is None:            # Apex: if (missing == null)
    print("missing is None (null)")

# ---------------------------------------------------------------
# 3. Lists = List<String> in Apex
# ---------------------------------------------------------------
statuses = ["Open", "Closed", "On Hold"]
statuses.append("Open")                 # Apex: statuses.add('Open')
print("First status:", statuses[0])     # index starts at 0, like Apex
print("How many:", len(statuses))       # Apex: statuses.size()
print('All Statuses : ', statuses)

for s in statuses:                      # Apex: for (String s : statuses)
    print(" -", s)

# ---------------------------------------------------------------
# 4. Dictionaries = Map<String, Object> in Apex.
#    A Salesforce record in Python is a dict.
# ---------------------------------------------------------------
client = {
    "Name": "José Müller Ltd",
    "Legacy_Id__c": "C-001",
    "Phone": None,
}
print("Client name:", client["Name"])          # Apex: client.get('Name')
client["Load_Batch__c"] = "MIG-01" 
client[1] = "Legacy Number"          # key must be text "001" - a number can't start with 0            # Apex: client.put(...)
for s in client.keys():
    print(" - ", client.get(s))
print("All keys:", list(client.keys()))
print("Phone or default:", client.get("Phone") or "(blank)")

# A list of dicts = List<Account>. This is what a SOQL query gives you.
clients = [
    {"Name": "Acme", "Legacy_Id__c": "C-001"},
    {"Name": "Zoë Ltd", "Legacy_Id__c": "C-002"},
    {"Name": "Acme Copy", "Legacy_Id__c": "C-001"},   # duplicate legacy id!
]
for c in clients:
    print(c["Legacy_Id__c"], "->", c["Name"])

# ---------------------------------------------------------------
# 5. Sets = Set<String> in Apex: find duplicates
# ---------------------------------------------------------------
seen = set()
for c in clients:
    if c["Legacy_Id__c"] in seen:
        print("DUPLICATE legacy id:", c["Legacy_Id__c"])
    seen.add(c["Legacy_Id__c"])

# ===============================================================
# EXERCISES - change the code above or add below, then re-run:
#  a) Add a 4th client with a blank Name "" and print "Name missing"
#     for any client whose Name is empty  (hint: if not c["Name"]:)
#  b) Count how many clients have Legacy_Id__c == "C-001"
#  c) Make an f-string that prints: "Client C-002 is Zoë Ltd"
# ===============================================================
