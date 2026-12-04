"""Local PEP: redeem a coupon only if BOTH PDPs allow it (OpenFGA = entitlement, Cerbos = region).

Teaching code: it prints the decision. A real PEP would allow or block the action itself.

Not in this demo, but a real PEP should also:
  - send an X-Request-ID header to every PDP and log it, so one request can be followed across them
  - check that the discovery document's policy_decision_point matches the URL it was fetched from,
    and discard the document if it does not
"""
import json
import os
import urllib.request
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv(override=True)  # FGA_API_URL, FGA_API_TOKEN, FGA_STORE_ID from the project root .env
CERBOS_URL = os.environ.get("CERBOS_URL", "http://localhost:3592")


def call(url, body=None, token=None):
    """GET (no body) or POST (with body). The token is only sent to the PDP it belongs to."""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body else None
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=5))


def allowed(url, request, token=None):
    """Fail closed: anything other than a clear boolean true (error, timeout, odd answer) is a DENY."""
    try:
        return call(url, request, token)["decision"] is True
    except Exception as e:
        print(f"   PDP error ({e}). Treating it as DENY.")
        return False


def show(data):
    print("   ", json.dumps(data, indent=2).replace("\n", "\n    "))


# Discovery: each PDP tells us where its AuthZEN evaluation endpoint is
openfga = call(f"{os.environ['FGA_API_URL']}/.well-known/authzen-configuration/{os.environ['FGA_STORE_ID']}",
               token=os.environ["FGA_API_TOKEN"])["access_evaluation_endpoint"]
cerbos = call(f"{CERBOS_URL}/.well-known/authzen-configuration")["access_evaluation_endpoint"]
print(f"OpenFGA evaluation endpoint: {openfga}\nCerbos evaluation endpoint:  {cerbos}")


def redeem(user, country, coupon="gold-welcome", now=None):
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")  # the PEP's own clock
    print(f"\n{'=' * 70}\n{user} tries to redeem {coupon} from {country} at {now}\n{'=' * 70}")

    # PDP 1, OpenFGA: stores the facts (anne = gold member, the promotion window), so the PEP names
    # who / what / on which, plus the one fact only it knows: the current time, sent as "context".
    request = {
        "subject": {"type": "user", "id": user},
        "action": {"name": "redeem"},
        "resource": {"type": "coupon", "id": coupon},
        "context": {"current_time": now},
    }
    print("\n1. OpenFGA already stores each user's tier and the promotion window.")
    print("   The PEP sends subject, action, resource, plus the current time in 'context':")
    show(request)
    if not allowed(openfga, request, os.environ["FGA_API_TOKEN"]):
        print("   -> DENY (not entitled to this coupon, or the promotion is not running). Cerbos is never asked.")
        return

    # PDP 2, Cerbos: stores nothing, so the PEP adds the fact it knows (where the request came from).
    # This line is our tiny "adapter": it puts the country where Cerbos reads it.
    request["subject"]["properties"] = {"country": country}
    print("\n2. Cerbos stores no data. The PEP adds the facts the policy needs, here the country:")
    show(request)
    if allowed(cerbos, request):
        print("   -> ALLOW. Both PDPs agreed: redemption goes through.")
    else:
        print("   -> DENY (redemption not allowed from this country).")


redeem("anne", "AR")  # entitled + allowed region  -> ALLOW
redeem("anne", "US")  # entitled + wrong region    -> denied by Cerbos
redeem("bob", "AR")   # not entitled (silver)      -> denied by OpenFGA
redeem("anne", "AR", now="2027-02-01T12:00:00Z")  # promotion over -> denied by OpenFGA (context)
