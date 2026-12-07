"""Shared Salesforce connection for every migration script.

Login options, checked in this order:
  1. SF_CLI_ORG       - reuse the Salesforce CLI's OAuth session for that org alias
  2. SF_CONSUMER_KEY  - OAuth 2.0 client credentials (External Client App)
  3. otherwise        - username + password + security token (SOAP login, retiring)
"""
import json
import os
import shutil
import subprocess

from dotenv import load_dotenv
from simple_salesforce import Salesforce

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def _run_sf(sf_exe: str, *args: str) -> dict:
    out = subprocess.run([sf_exe, *args, "--json"],
                         capture_output=True, text=True, check=False)
    data = json.loads(out.stdout)
    if data.get("status") != 0:
        raise RuntimeError(f"'sf {' '.join(args)}' failed: {data.get('message')}")
    return data["result"]


def _from_sf_cli(alias: str, version: str) -> Salesforce:
    sf_exe = shutil.which("sf") or shutil.which("sf.cmd")
    if not sf_exe:
        raise RuntimeError("Salesforce CLI 'sf' not found on PATH")
    try:
        # org display pings the org, which refreshes an expired session.
        org = _run_sf(sf_exe, "org", "display", "--target-org", alias)
        token = org.get("accessToken", "")
        if not token or token.startswith("[REDACTED"):
            # Newer CLI versions hide the token in org display.
            token = _run_sf(sf_exe, "org", "auth", "show-access-token",
                            "--target-org", alias)["accessToken"]
    except RuntimeError as exc:
        raise RuntimeError(f"{exc}\nRe-login with: sf org login web --alias {alias}") from exc
    return Salesforce(instance_url=org["instanceUrl"], session_id=token, version=version)


def get_sf() -> Salesforce:
    version = os.getenv("SF_API_VERSION", "64.0")

    if os.getenv("SF_CLI_ORG"):
        return _from_sf_cli(os.environ["SF_CLI_ORG"], version)

    domain = os.environ["SF_DOMAIN"]
    if os.getenv("SF_CONSUMER_KEY"):
        return Salesforce(
            consumer_key=os.environ["SF_CONSUMER_KEY"],
            consumer_secret=os.environ["SF_CONSUMER_SECRET"],
            domain=domain,
            version=version,
        )

    return Salesforce(
        username=os.environ["SF_USERNAME"],
        password=os.environ["SF_PASSWORD"],
        security_token=os.environ["SF_SECURITY_TOKEN"],
        domain=domain,
        version=version,
    )
