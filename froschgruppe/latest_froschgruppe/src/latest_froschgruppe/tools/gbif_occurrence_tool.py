import requests
from typing import Dict, Any, List, Tuple

from crewai.tools import BaseTool

GBIF_OCCURRENCE_SEARCH = "https://api.gbif.org/v1/occurrence/search"


def _cluster_key(lat: float, lon: float, precision: float = 0.05) -> Tuple[float, float]:
    # ~0.05° ~ wenige km (je nach Breite) – gut als “Hotspot-Kachel”
    return (round(lat / precision) * precision, round(lon / precision) * precision)


class GBIFOccurrenceTool(BaseTool):
    name: str = "GBIF Occurrence Explorer"
    description: str = (
        "Sucht GBIF-Beobachtungsdaten (Occurrences) für eine Art (scientificName), "
        "optional nach Land und Zeitraum. Gibt Hotspot-Cluster (Lat/Lon) zurück."
    )

    def _run(
        self,
        scientific_name: str,
        country: str = "DE",
        year_from: int | None = None,
        year_to: int | None = None,
        limit: int = 300,
    ) -> str:
        params: Dict[str, Any] = {
            "scientificName": scientific_name,
            "country": country,
            "hasCoordinate": "true",
            "limit": min(int(limit), 300),
            "offset": 0,
        }

        if year_from is not None:
            yf = int(year_from)
            yt = int(year_to if year_to is not None else year_from)
            params["year"] = f"{yf},{yt}"

        results: List[Dict[str, Any]] = []
        fetched = 0
        limit = int(limit)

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

            if fetched >= int(data.get("count", 0) or 0):
                break

        # cluster
        cluster: Dict[Tuple[float, float], int] = {}
        for row in results:
            lat = row.get("decimalLatitude")
            lon = row.get("decimalLongitude")
            if lat is None or lon is None:
                continue
            key = _cluster_key(float(lat), float(lon))
            cluster[key] = cluster.get(key, 0) + 1

        top = sorted(cluster.items(), key=lambda x: x[1], reverse=True)[:10]

        lines: List[str] = []
        lines.append(f"## GBIF Hotspots – {scientific_name} ({country})")
        lines.append(f"- Treffer geladen: **{len(results)}** (max requested: {limit})")
        if year_from is not None:
            lines.append(f"- Zeitraum: **{year_from}–{year_to if year_to is not None else year_from}**")
        lines.append("")
        lines.append("| Rang | Lat | Lon | Beobachtungen | Google Maps |")
        lines.append("|---:|---:|---:|---:|---|")

        for i, ((clat, clon), cnt) in enumerate(top, start=1):
            gmaps = f"https://www.google.com/maps?q={clat},{clon}"
            lines.append(f"| {i} | {clat:.4f} | {clon:.4f} | {cnt} | {gmaps} |")

        if not top:
            lines.append("\nKeine Hotspots gefunden (evtl. Land/Art/Zeitraum anpassen).")

        return "\n".join(lines)
