#!/usr/bin/python
"""A module that handles expenses"""

# models.py
import json
import csv
from dataclasses import dataclass, asdict
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict, Optional, Any

DATE_FORMAT = "%Y-%m-%d"
DATA_FILE = Path("expenses.json")


def parse_date(s: str) -> date:
    """Convert string to date using YYYY-MM-DD format."""
    return datetime.strptime(s, DATE_FORMAT).date()


@dataclass
class Expense:
    amount: float
    category: str
    date: str
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Expense":
        return Expense(
            amount=float(d["amount"]),
            category=d["category"],
            date=d["date"],
            description=d.get("description", "")
        )


class Tracker:
    """Main tracker class to handle expenses, budgets, and file operations."""

    def __init__(self, path: Path = DATA_FILE):
        self.path = path
        self.expenses: List[Expense] = []
        self.budgets: Dict[str, float] = {}
        self._load()

    
    def _load(self):
        """Load data from JSON file."""
        if not self.path.exists():
            self._save()
            return
        try:
            raw = json.loads(self.path.read_text())
            self.expenses = [Expense.from_dict(e) for e in raw.get("expenses", [])]
            self.budgets = raw.get("budgets", {})
        except Exception:
            print("⚠️ Warning: Could not read data file. Starting fresh.")
            self.expenses = []
            self.budgets = {}
            self._save()

    def _save(self):
        """Save all data to JSON file."""
        data = {
            "expenses": [e.to_dict() for e in self.expenses],
            "budgets": self.budgets
        }
        self.path.write_text(json.dumps(data, indent=2))

    
    def add_expense(self, amount: float, category: str, date_obj: date, description: str = ""):
        if amount <= 0:
            raise ValueError("Amount must be positive.")
        expense = Expense(
            amount=round(amount, 2),
            category=category.strip(),
            date=date_obj.strftime(DATE_FORMAT),
            description=description.strip()
        )
        self.expenses.append(expense)
        self._save()

    def list_expenses(self, sort_by: str = "date") -> List[Expense]:
        if sort_by == "amount":
            return sorted(self.expenses, key=lambda e: e.amount)
        return sorted(self.expenses, key=lambda e: e.date, reverse=True)

    def filter_expenses(
        self,
        category: Optional[str] = None,
        start: Optional[date] = None,
        end: Optional[date] = None
    ) -> List[Expense]:
        """Filter expenses by category or date range."""
        results = []
        for e in self.expenses:
            e_date = datetime.strptime(e.date, DATE_FORMAT).date()
            if category and e.category.lower() != category.lower():
                continue
            if start and e_date < start:
                continue
            if end and e_date > end:
                continue
            results.append(e)
        return sorted(results, key=lambda x: x.date, reverse=True)

    
    def report_totals_by_category(self) -> Dict[str, float]:
        totals: Dict[str, float] = {}
        for e in self.expenses:
            totals[e.category] = totals.get(e.category, 0) + e.amount
        return totals

    def report_monthly_totals(self) -> Dict[str, float]:
        totals: Dict[str, float] = {}
        for e in self.expenses:
            ym = e.date[:7]
            totals[ym] = totals.get(ym, 0) + e.amount
        return totals
    
    def set_budget(self, category: str, amount: float):
        self.budgets[category] = amount
        self._save()

    def get_budget(self, category: str) -> Optional[float]:
        return self.budgets.get(category)

    
    def export_csv(self, csv_path: Path):
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["amount", "category", "date", "description"])
            for e in self.expenses:
                writer.writerow([f"{e.amount:.2f}", e.category, e.date, e.description])
