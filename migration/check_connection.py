"""Step 1 check: log in, show who we are, the API limits and data storage."""
from sf_connect import get_sf

sf = get_sf()
print(f"Connected to {sf.sf_instance} on API v{sf.sf_version}")

ident = sf.restful("chatter/users/me")
print(f"Running as: {ident['username']} ({ident['name']})")

limits = sf.limits()
api = limits["DailyApiRequests"]
storage = limits["DataStorageMB"]
print(f"Daily API requests: {api['Remaining']} of {api['Max']} left")
print(f"Data storage: {storage['Max'] - storage['Remaining']} MB used of {storage['Max']} MB")

print("Account count:", sf.query("SELECT COUNT() FROM Account")["totalSize"])
