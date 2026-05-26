from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Record:
    data: dict[str, Any]
    source: str
    timestamp: datetime = field(default_factory=datetime.utcnow)


class BaseIngestor(ABC):
    def __init__(self, source: str):
        self.source = source
        self._records: list[Record] = []

    @abstractmethod
    def fetch(self) -> list[dict[str, Any]]:
        pass

    def ingest(self) -> list[Record]:
        raw = self.fetch()
        self._records = [Record(data=item, source=self.source) for item in raw]
        return self._records


class FileIngestor(BaseIngestor):
    def __init__(self, filepath: str):
        super().__init__(source=filepath)
        self.filepath = filepath

    def fetch(self) -> list[dict[str, Any]]:
        import json
        with open(self.filepath) as f:
            data = json.load(f)
        return data if isinstance(data, list) else [data]


class APIIngestor(BaseIngestor):
    def __init__(self, url: str, headers: dict[str, str] | None = None):
        super().__init__(source=url)
        self.url = url
        self.headers = headers or {}

    def fetch(self) -> list[dict[str, Any]]:
        import urllib.request
        import json
        req = urllib.request.Request(self.url, headers=self.headers)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
        return data if isinstance(data, list) else [data]


class Pipeline:
    def __init__(self, ingestors: list[BaseIngestor]):
        self.ingestors = ingestors

    def run(self) -> list[Record]:
        all_records: list[Record] = []
        for ingestor in self.ingestors:
            records = ingestor.ingest()
            all_records.extend(records)
            print(f"[{ingestor.source}] ingested {len(records)} records")
        return all_records
