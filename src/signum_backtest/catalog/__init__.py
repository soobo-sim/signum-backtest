"""Pattern catalog — stores and loads historical box/trend pattern cases."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any


@dataclass
class PatternCase:
    """A single pattern case for the catalog."""

    pattern_id: str
    style: str          # "box_mean_reversion" | "trend_following"
    pair: str
    start_time: str     # ISO format
    end_time: str       # ISO format
    outcome: str        # "win" | "loss" | "breakeven"
    pnl_pct: float
    notes: str = ""
    params: dict[str, Any] = field(default_factory=dict)


class PatternCatalog:
    """Manages a collection of historical pattern cases.

    Stores cases as JSON Lines for easy appending and loading.
    """

    def __init__(self, catalog_path: Path) -> None:
        self._path = catalog_path
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, case: PatternCase) -> None:
        with self._path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(case)) + "\n")

    def load_all(self) -> list[PatternCase]:
        if not self._path.exists():
            return []
        cases: list[PatternCase] = []
        with self._path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    cases.append(PatternCase(**json.loads(line)))
        return cases

    def filter_by_style(self, style: str) -> list[PatternCase]:
        return [c for c in self.load_all() if c.style == style]

    def summary(self) -> dict[str, Any]:
        cases = self.load_all()
        if not cases:
            return {"total": 0}
        wins = sum(1 for c in cases if c.outcome == "win")
        losses = sum(1 for c in cases if c.outcome == "loss")
        return {
            "total": len(cases),
            "wins": wins,
            "losses": losses,
            "win_rate": wins / len(cases) if cases else 0.0,
        }
