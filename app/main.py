from fastapi import FastAPI, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pathlib import Path
import json, httpx
from typing import Dict, Any, List

from .pge import fetch_json, geojson_to_sites
from .providers.stations import get_all_stations

BASE = Path(__file__).resolve().parent
app = FastAPI(title="NZ Paragliding App (PGE-enabled)")

app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

@app.get("/")
def root():
    return FileResponse(BASE / "static" / "index.html")

@app.get("/google")
def google():
    return FileResponse(BASE / "static" / "google.html")

@app.get("/api/sites")
def get_sites():
    with open(BASE / "data" / "sites.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return JSONResponse(data)

@app.get("/api/health")
def health():
    return {"ok": True}

@app.get("/api/wx")
async def wx(lat: float, lon: float) -> Dict[str, Any]:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        "&hourly=wind_speed_10m,wind_direction_10m,wind_gusts_10m"
        "&forecast_days=1&timezone=auto"
    )
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        r.raise_for_status()
        return r.json()

@app.get("/api/stations")
async def stations() -> List[Dict[str, Any]]:
    return await get_all_stations()

@app.get("/api/pge/country")
async def pge_country(iso: str = "nz"):
    path = "/api/geojson/getCountrySites.php"
    params = {"iso": iso, "style": "detailled"}
    data = await fetch_json(path, params)
    return JSONResponse(geojson_to_sites(data))

@app.get("/api/pge/bbox")
async def pge_bbox(south: float, north: float, west: float, east: float):
    path = "/api/geojson/getBoundingBoxSites.php"
    params = {"south": south, "north": north, "west": west, "east": east, "style": "detailled"}
    data = await fetch_json(path, params)
    return JSONResponse(geojson_to_sites(data))

@app.get("/api/pge/around")
async def pge_around(lat: float, lon: float, distance: float = 30):
    path = "/api/geojson/getAroundLatLngSites.php"
    params = {"lat": lat, "lng": lon, "distance": distance, "style": "detailled"}
    data = await fetch_json(path, params)
    return JSONResponse(geojson_to_sites(data))
