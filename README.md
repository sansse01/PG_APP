# NZ Paragliding App (PGE-enabled)

## Setup
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- http://127.0.0.1:8000/ (MapLibre)


### Basemap (OpenFreeMap)
- No API key required. The MapLibre style URL is:
  `https://tiles.openfreemap.org/styles/liberty`
- Please include attribution:
  - “© OpenFreeMap | © OpenMapTiles | © OpenStreetMap contributors”
  - “Site data © ParaglidingEarth (CC BY-SA 3.0)”
