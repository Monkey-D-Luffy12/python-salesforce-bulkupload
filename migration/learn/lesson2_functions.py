# LESSON 2 - functions, errors and imports
# Run it:  python learn\lesson2_functions.py
from datetime import datetime     # import = using a class from a library


# ---------------------------------------------------------------
# 1. Functions. Apex:  public static String clean(String value) { ... }
#    Python: "def", a colon, and an indented body. No types needed.
# ---------------------------------------------------------------
def clean_text(value):
    """Turn blanks into None and trim spaces (like String.trim())."""
    if value is None:
        return None
    value = value.strip()
    if value == "":
        return None
    return value


print(repr(clean_text("  José  ")))   # repr shows quotes so you can see spaces
print(repr(clean_text("   ")))        # -> None


# Default parameter values (Apex has no direct equivalent)
def make_batch_id(prefix="MIG"):
    return f"{prefix}-{datetime.now():%Y%m%d-%H%M%S}"


print(make_batch_id())
print(make_batch_id("TEST"))


# ---------------------------------------------------------------
# 2. try / except = try / catch in Apex
#    Messy legacy dates: try several formats until one works.
# ---------------------------------------------------------------
def to_iso_date(text):
    """Convert '05/12/2026', '2026-12-05', '5 Dec 2026' -> '2026-12-05'."""
    if not text:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d %b %Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(text.strip(), fmt).strftime("%Y-%m-%d")
        except ValueError:          # Apex: catch (TypeException e)
            continue                # try the next format
    return None                     # nothing matched


for raw in ["2026-12-05", "05/12/2026", "5 Dec 2026", "yesterday", ""]:
    print(f"{raw!r:15} -> {to_iso_date(raw)}")


# ---------------------------------------------------------------
# 3. Raising your own error = throw new MyException() in Apex
# ---------------------------------------------------------------
def require(row, column):
    if not row.get(column):
        raise ValueError(f"Required column '{column}' is blank")
    return row[column]


row = {"Name": "Acme", "Legacy_Id__c": ""}
try:
    require(row, "Legacy_Id__c")
except ValueError as e:
    print("Caught:", e)

# ===============================================================
# EXERCISES
#  a) Add the format "%m/%d/%Y" and see what "12/31/2026" becomes.
#     Why is "05/12/2026" ambiguous? (5 Dec or May 12?)
#  b) Write def to_amount(text) that turns "$1,250.50" into 1250.5
#     (hint: text.replace("$", "").replace(",", ""), then float(...))
#  c) Call require(row, "Name") - what happens? Then a missing key: "Phone"
# ===============================================================
