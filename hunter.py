"""Optional Hunter v2 integration. No credentials stored and no sending endpoints."""
import requests

BASE = "https://api.hunter.io/v2"
class HunterError(Exception):
    pass

def request_data(endpoint, key, params):
    if not key:
        raise HunterError("Hunter API key is missing.")
    try:
        response = requests.get(BASE + "/" + endpoint, params=params,
                                headers={"X-API-KEY": key, "Accept": "application/json"},
                                timeout=15, allow_redirects=False)
    except requests.RequestException:
        raise HunterError("Hunter could not be reached. Try again later.") from None
    if response.status_code != 200:
        raise HunterError(f"Hunter returned HTTP {response.status_code}; check your key, access and credits.")
    try:
        data = response.json().get("data")
    except (ValueError, AttributeError):
        data = None
    if not isinstance(data, dict):
        raise HunterError("Unexpected Hunter response.")
    return data

def domain_search(domain, key):
    data = request_data("domain-search", key, {"domain": domain, "type": "personal", "limit": 10})
    return data.get("emails") or []

def verify_email(email, key):
    return request_data("email-verifier", key, {"email": email})