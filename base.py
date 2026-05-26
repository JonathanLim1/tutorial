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

    @abstractmethod
    def fetch(self) -> list[dict[str, Any]]:
        pass

    def ingest(self) -> list[Record]:
        raw = self.fetch()
        return [Record(data=item, source=self.source) for item in raw]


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
