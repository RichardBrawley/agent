import os
import time
import requests
from typing import Any, Dict, List, Optional, Tuple

BASE_URL = os.getenv("SPACEX_BASE_URL", "https://api.spacexdata.com/v4")

class SpaceXError(Exception):
    pass

def _get(path: str, timeout: float = 15.0) -> Dict[str, Any] | List[Dict[str, Any]]:
    url = f"{BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    try:
        resp = requests.get(url, timeout=timeout)
        if resp.status_code >= 400:
            raise SpaceXError(f"HTTP {resp.status_code} for {url}: {resp.text[:200]}")
        return resp.json()
    except requests.RequestException as e:
        raise SpaceXError(f"Request failed for {url}: {e}") from e

def _post(path: str, payload: Dict[str, Any], timeout: float = 20.0) -> Dict[str, Any]:
    url = f"{BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    try:
        resp = requests.post(url, json=payload, timeout=timeout)
        if resp.status_code >= 400:
            raise SpaceXError(f"HTTP {resp.status_code} for {url}: {resp.text[:200]}")
        return resp.json()
    except requests.RequestException as e:
        raise SpaceXError(f"Request failed for {url}: {e}") from e

# ----- Core tools -----

def next_launch() -> Dict[str, Any]:
    """Return the next scheduled launch."""
    return _get("launches/next")

def latest_launch() -> Dict[str, Any]:
    """Return the most recent completed launch."""
    return _get("launches/latest")

def get_rocket(rocket_id: str) -> Dict[str, Any]:
    return _get(f"rockets/{rocket_id}")

def get_launchpad(launchpad_id: str) -> Dict[str, Any]:
    return _get(f"launchpads/{launchpad_id}")

def get_payload(payload_id: str) -> Dict[str, Any]:
    return _get(f"payloads/{payload_id}")

def get_launch_by_name(name: str) -> List[Dict[str, Any]]:
    """Fuzzy search launches by name using the /launches/query endpoint."""
    q = {
        "query": { "name": {"$regex": name, "$options": "i"} },
        "options": { "limit": 5, "sort": { "date_utc": "asc" } }
    }
    res = _post("launches/query", q)
    return res.get("docs", [])

def count_launches_by_year(year: int) -> int:
    """Count launches in a given calendar year."""
    q = {
        "query": {
            "date_utc": {
                "$gte": f"{year}-01-01T00:00:00.000Z",
                "$lte": f"{year}-12-31T23:59:59.999Z"
            }
        },
        "options": { "limit": 0 }  # we only need the total
    }
    res = _post("launches/query", q)
    return int(res.get("totalDocs", 0))

def filter_launches(success: Optional[bool] = None,
                    rocket_name: Optional[str] = None,
                    site_regex: Optional[str] = None,
                    limit: int = 10,
                    sort_desc: bool = True) -> List[Dict[str, Any]]:
    """Filter launches by success, rocket name (via rocket lookup), and launchpad name regex."""
    query: Dict[str, Any] = {}
    if success is not None:
        query["success"] = success

    # If rocket_name is provided, map it to rocket ids via /rockets/query
    if rocket_name:
        rockets = _post("rockets/query", {
            "query": {"name": {"$regex": rocket_name, "$options": "i"}},
            "options": {"limit": 5}
        })
        rocket_ids = [r["_id"] for r in rockets.get("docs", [])]
        if rocket_ids:
            query["rocket"] = {"$in": rocket_ids}
        else:
            return []

    if site_regex:
        # lookup launchpads by name
        lps = _post("launchpads/query", {
            "query": {"name": {"$regex": site_regex, "$options": "i"}},
            "options": {"limit": 10}
        })
        lp_ids = [lp["_id"] for lp in lps.get("docs", [])]
        if lp_ids:
            query["launchpad"] = {"$in": lp_ids}
        else:
            return []

    payload = {
        "query": query,
        "options": {
            "limit": limit,
            "sort": {"date_utc": "desc" if sort_desc else "asc"},
            "populate": ["rocket", "launchpad"]  # get names in-line when possible
        }
    }
    res = _post("launches/query", payload)
    return res.get("docs", [])

def most_recent_from_site(site_regex: str) -> Optional[Dict[str, Any]]:
    """Return most recent launch from launchpad name matching regex."""
    launches = filter_launches(success=None, rocket_name=None, site_regex=site_regex, limit=1, sort_desc=True)
    return launches[0] if launches else None
