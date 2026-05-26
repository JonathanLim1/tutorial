import urllib.request
import urllib.parse
import json

from base import BaseIngestor

BASE_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoIngestor(BaseIngestor):
    """Ingest hourly weather forecast data from Open-Meteo. Free, no API key needed."""

    def __init__(
        self,
        locations: list[dict],  # [{"name": "Singapore", "lat": 1.35, "lon": 103.8}, ...]
        variables: list[str] | None = None,
        forecast_days: int = 3,
    ):
        super().__init__(source="open_meteo")
        self.locations = locations
        self.variables = variables or ["temperature_2m", "precipitation", "windspeed_10m"]
        self.forecast_days = forecast_days

    def fetch(self) -> list[dict]:
        records = []
        for loc in self.locations:
            params = urllib.parse.urlencode({
                "latitude": loc["lat"],
                "longitude": loc["lon"],
                "hourly": ",".join(self.variables),
                "forecast_days": self.forecast_days,
            })
            with urllib.request.urlopen(f"{BASE_URL}?{params}") as resp:
                data = json.loads(resp.read())

            hourly = data["hourly"]
            times = hourly["time"]
            for i, t in enumerate(times):
                record = {"location": loc["name"], "time": t}
                for var in self.variables:
                    record[var] = hourly[var][i]
                records.append(record)
        return records


if __name__ == "__main__":
    locations = [
        {"name": "Singapore", "lat": 1.35, "lon": 103.8},
        {"name": "Tokyo", "lat": 35.68, "lon": 139.69},
    ]
    ingestor = OpenMeteoIngestor(locations=locations, forecast_days=1)
    records = ingestor.ingest()
    for r in records[:5]:
        print(r.data)
