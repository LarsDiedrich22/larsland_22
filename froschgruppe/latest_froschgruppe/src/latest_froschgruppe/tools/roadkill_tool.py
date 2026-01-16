from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, Tuple
import requests

from crewai.tools import BaseTool

GBIF_OCCURRENCE_SEARCH = "https://api.gbif.org/v1/occurrence/search"

# Roadkill (Citizen Science) Dataset auf GBIF (aus Suchergebnis):
# https://www.gbif.org/dataset/d0d5ef85-71b2-4da6-b6f6-c1c3d60987d3
DEFAULT_ROADKILL_DATASET_KEY = "d0d5ef85-71b2-4da6-b6f6-c1c3d60987d3"


def _cluster_key(lat: float, lon: float, precision: float = 0.05) -> Tuple[float, float]:
    return (round(lat / precision) * precision, round(lon / precision) * precision)


@dataclass
class RoadkillGBIFTool(BaseTool):
    name: str = "Roadkill Hotspot Finder (GBIF)"
    description: str = (
        "Nutzt GBIF-Roadkill-Datasets (default: Roadkill citizen science) "
        "und erzeugt Hotspots, optional für eine Art und Land."
    )

    def _run(
        self,
        country: str = "DE",
        scientific_name: Optional[str] = None,
        dataset_key: str = DEFAULT_ROADKILL_DATASET_KEY,
        year_from: Optional[int] = None,
        year_to: Optional[int] = None,
        limit: int = 300,
    ) -> str:
        params: Dict[str, Any] = {
            "datasetKey": dataset_key,
            "country": country,
            "hasCoordinate": "true",
            "limit": min(limit, 300),
            "offset": 0,
        }
        if scientific_name:
            params["scientificName"] = scientific_name
        if year_from:
            params["year"] = f"{year_from},{year_to or year_from}"

        results: List[Dict[str, Any]] = []
        fetched = 0

        while fetched < limit:
            params["offset"] = fetched
            r = requests.get(GBIF_OCCURRENCE_SEARCH, params=params, timeout=30)
            r.raise_for_status()
            data = r.json()
            batch = data.get("results", [])
            if not batch:
                break
            results.extend(batch)
            fetched += len(batch)
            if fetched >= data.get("count", 0):
                break

        cluster: Dict[Tuple[float, float], int] = {}
        for row in results:
            lat = row.get("decimalLatitude")
            lon = row.get("decimalLongitude")
            if lat is None or lon is None:
                continue
            key = _cluster_key(float(lat), float(lon))
            cluster[key] = cluster.get(key, 0) + 1

        top = sorted(cluster.items(), key=lambda x: x[1], reverse=True)[:10]

        title = "## Roadkill Hotspots (GBIF)"
        if scientific_name:
            title += f" – {scientific_name}"
        title += f" ({country})"

        lines = [title]
        lines.append(f"- DatasetKey: `{dataset_key}`")
        lines.append(f"- Treffer geladen: **{len(results)}**")
        if year_from:
            lines.append(f"- Zeitraum: **{year_from}–{year_to or year_from}**")
        lines.append("")
        lines.append("| Rang | Lat | Lon | Roadkill-Funde | Google Maps |")
        lines.append("|---:|---:|---:|---:|---|")

        for i, ((clat, clon), cnt) in enumerate(top, start=1):
            gmaps = f"https://www.google.com/maps?q={clat},{clon}"
            lines.append(f"| {i} | {clat:.4f} | {clon:.4f} | {cnt} | {gmaps} |")

        if not top:
            lines.append("\nKeine Hotspots gefunden – ggf. Land/Dataset/Zeitraum anpassen.")

        return "\n".join(lines)
