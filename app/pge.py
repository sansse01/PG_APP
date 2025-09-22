import os, time
from typing import Dict, Any
import httpx

PGE_BASE = "https://www.paraglidingearth.com"
USER_AGENT = os.getenv("PGE_USER_AGENT", "nzpg-app/1.0 (contact: you@example.com)")
TTL = int(os.getenv("PGE_TTL_SECONDS", "900"))

_cache: Dict[str, Dict[str, Any]] = {}

def _make_key(path: str, params: Dict[str, Any]) -> str:
    return path + "?" + "&".join(f"{k}={v}" for k,v in sorted(params.items()))

def _cache_get(key: str):
    entry = _cache.get(key)
    if entry and time.time() - entry["ts"] < TTL:
        return entry["data"]
    return None

def _cache_set(key: str, data: Any):
    _cache[key] = {"ts": time.time(), "data": data}
    return data

async def fetch_json(path: str, params: Dict[str, Any]) -> Dict[str, Any]:
    key = _make_key(path, params)
    cached = _cache_get(key)
    if cached is not None:
        return cached
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient(timeout=20, headers=headers) as client:
        r = await client.get(PGE_BASE + path, params=params)
        r.raise_for_status()
        data = r.json()
    return _cache_set(key, data)

def pge_feature_to_site(feat: Dict[str, Any]) -> Dict[str, Any]:
    p = feat.get("properties", {})
    geom = feat.get("geometry", {}) or {}
    coords = geom.get("coordinates") or [None, None]
    lon, lat = (coords + [None, None])[:2]
    return {
        "id": f"pge-{p.get('pge_site_id')}",
        "name": p.get("name"),
        "type": "launch",
        "club": "ParaglidingEarth",
        "lat": lat,
        "lon": lon,
        "altitude_m": p.get("takeoff_altitude"),
        "notes": (p.get("flight_rules") or p.get("takeoff_description") or "")[:800],
        "source_url": p.get("pge_link")
    }

def geojson_to_sites(geojson: Dict[str, Any]) -> Dict[str, Any]:
    feats = geojson.get("features", [])
    out = [pge_feature_to_site(f) for f in feats if f.get("geometry", {}).get("type") == "Point"]
    return {"sites": out}
