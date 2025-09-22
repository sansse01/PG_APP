import time
from typing import List, Dict

class ProviderBase:
    async def fetch(self) -> List[Dict]:
        raise NotImplementedError

class ExampleLocalProvider(ProviderBase):
    async def fetch(self) -> List[Dict]:
        return [{
            "name": "Coronet Anemometer",
            "lat": -44.9385,
            "lon": 168.7383,
            "wind_kts": 12,
            "gust_kts": 18,
            "dir_deg": 310,
            "ts": int(time.time())
        }]

PROVIDERS = [ExampleLocalProvider()]

async def get_all_stations() -> List[Dict]:
    out: List[Dict] = []
    for p in PROVIDERS:
        try:
            out.extend(await p.fetch())
        except Exception:
            pass
    return out
