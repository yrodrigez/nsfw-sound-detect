import csv
from pathlib import Path


class ClassLabelsRepository:
    def __init__(self, entries: dict[int, tuple[str, str]]) -> None:
        self._entries = entries

    @classmethod
    def from_csv(cls, path: Path) -> "ClassLabelsRepository":
        entries: dict[int, tuple[str, str]] = {}
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                entries[int(row["index"])] = (row["mid"], row["display_name"])
        return cls(entries)

    def get(self, index: int) -> tuple[str, str]:
        return self._entries[index]

    def __len__(self) -> int:
        return len(self._entries)
