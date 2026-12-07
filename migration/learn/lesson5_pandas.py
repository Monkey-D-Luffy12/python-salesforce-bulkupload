# LESSON 5 - pandas: Excel-like tables in Python (the heart of data cleaning)
# Run it:  python learn\lesson5_pandas.py
import os

import pandas as pd       # "pd" is the usual short name

pd.set_option("display.width", 200)          # show wide tables without "..."
pd.set_option("display.max_columns", 20)
# Folder of this file. With Shift+Enter there is no __file__, so fall back to the workspace path.
here = os.path.dirname(os.path.abspath(globals().get("__file__", "")))
if not os.path.exists(os.path.join(here, "sample_clients.csv")):
    here = os.path.join(os.getcwd(), "migration", "learn")

# 1. Read a CSV into a DataFrame (= a table / a sheet in Excel)
#    dtype=str keeps everything as text, so "007" stays "007"
df = pd.read_csv(os.path.join(here, "sample_clients.csv"), dtype=str, encoding="utf-8")
print("Whole table:\n", df, "\n")
print("Rows, columns:", df.shape)
print("Columns:", list(df.columns))

# 2. One column = a Series (like one Excel column)
print("\nJust names:\n", df["Name"])

# 3. Clean every value in a column at once (no for-loop needed)
df["Name"] = df["Name"].str.strip()
df["Email"] = df["Email"].str.strip().str.lower()
df = df.replace({"": None, "N/A": None, "NULL": None})   # junk -> blank

# 4. Mixed date formats -> ISO yyyy-mm-dd
#    TRAP: parsing everything with dayfirst=True turns ISO "2022-07-01" into 7 Jan!
#    So parse real ISO dates first, then UK-style dates (05/12/2019 = 5 Dec) for the rest.
iso = pd.to_datetime(df["Since"], format="%Y-%m-%d", errors="coerce")
uk = pd.to_datetime(df["Since"], format="mixed", dayfirst=True, errors="coerce")
df["Since"] = iso.fillna(uk).dt.strftime("%Y-%m-%d")     # unparseable -> blank (NaN)

# 5. Filters (like a WHERE clause)
blanks = df[df["Email"].isna()]
print("\nRows with no email:\n", blanks[["Legacy_Id", "Name"]])

dupes = df[df.duplicated("Legacy_Id", keep=False)]
print("\nDuplicate legacy ids:\n", dupes[["Legacy_Id", "Name"]])

# 6. Add a column for every row at once
df["Load_Batch__c"] = "LESSON5"

# 7. Rename columns to Salesforce API names and save a new CSV
out = df.rename(columns={"Legacy_Id": "Legacy_Id__c", "Since": "Client_Since"})
out_path = os.path.join(here, "clients_clean.csv")
out.to_csv(out_path, index=False, encoding="utf-8")
print("\nCleaned table:\n", out)
print("\nSaved", out_path)

# ===============================================================
# EXERCISES
#  a) Print only clients from "London"  (hint: df[df["City"] == "London"])
#  b) Drop the duplicate rows, keeping the first: df.drop_duplicates("Legacy_Id")
#  c) Open clients_clean.csv in Excel/VS Code - are the accents (é, ü, ö) correct?
# ===============================================================
