#!/usr/bin/env python3
"""Simple inventory tracker with JSON persistence."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Iterable, List


DEFAULT_DB_PATH = Path("inventory.json")


@dataclass
class Item:
    sku: str
    name: str
    quantity: int
    location: str
    reorder_level: int

    @staticmethod
    def from_dict(data: Dict[str, object]) -> "Item":
        return Item(
            sku=str(data["sku"]),
            name=str(data["name"]),
            quantity=int(data["quantity"]),
            location=str(data["location"]),
            reorder_level=int(data["reorder_level"]),
        )


class Inventory:
    def __init__(self, path: Path = DEFAULT_DB_PATH) -> None:
        self.path = path
        self._items: Dict[str, Item] = {}
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            self._items = {}
            return
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self._items = {item["sku"]: Item.from_dict(item) for item in data}

    def save(self) -> None:
        payload = [asdict(item) for item in self._items.values()]
        self.path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    def list_items(self) -> List[Item]:
        return sorted(self._items.values(), key=lambda item: item.sku)

    def get(self, sku: str) -> Item | None:
        return self._items.get(sku)

    def add(self, item: Item) -> None:
        if item.sku in self._items:
            raise ValueError(f"SKU {item.sku} already exists")
        self._items[item.sku] = item
        self.save()

    def update(self, sku: str, **changes: object) -> Item:
        item = self._items.get(sku)
        if item is None:
            raise KeyError(f"SKU {sku} not found")
        for field, value in changes.items():
            if value is None:
                continue
            if field in {"quantity", "reorder_level"}:
                setattr(item, field, int(value))
            else:
                setattr(item, field, str(value))
        self.save()
        return item

    def remove(self, sku: str) -> Item:
        item = self._items.pop(sku, None)
        if item is None:
            raise KeyError(f"SKU {sku} not found")
        self.save()
        return item

    def adjust(self, sku: str, delta: int) -> Item:
        item = self._items.get(sku)
        if item is None:
            raise KeyError(f"SKU {sku} not found")
        item.quantity += delta
        self.save()
        return item

    def low_stock(self) -> List[Item]:
        return [item for item in self._items.values() if item.quantity <= item.reorder_level]

    def search(self, query: str) -> List[Item]:
        q = query.lower()
        return [
            item
            for item in self._items.values()
            if q in item.sku.lower() or q in item.name.lower() or q in item.location.lower()
        ]


def format_items(items: Iterable[Item]) -> str:
    lines = [
        f"{item.sku:10} | {item.name:25} | {item.quantity:8} | {item.location:12} | {item.reorder_level:13}"
        for item in items
    ]
    header = "SKU        | Name                      | Quantity | Location     | Reorder Level"
    divider = "-" * len(header)
    return "\n".join([header, divider, *lines]) if lines else "(no items)"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Track inventory items with a JSON datastore.")
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to JSON database (default: inventory.json).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new inventory item.")
    add_parser.add_argument("sku")
    add_parser.add_argument("name")
    add_parser.add_argument("quantity", type=int)
    add_parser.add_argument("location")
    add_parser.add_argument("reorder_level", type=int)

    list_parser = subparsers.add_parser("list", help="List all items.")
    list_parser.add_argument("--low", action="store_true", help="Only show low-stock items.")

    update_parser = subparsers.add_parser("update", help="Update an existing item.")
    update_parser.add_argument("sku")
    update_parser.add_argument("--name")
    update_parser.add_argument("--quantity", type=int)
    update_parser.add_argument("--location")
    update_parser.add_argument("--reorder-level", type=int, dest="reorder_level")

    remove_parser = subparsers.add_parser("remove", help="Remove an item.")
    remove_parser.add_argument("sku")

    adjust_parser = subparsers.add_parser("adjust", help="Adjust quantity by delta.")
    adjust_parser.add_argument("sku")
    adjust_parser.add_argument("delta", type=int)

    search_parser = subparsers.add_parser("search", help="Search for items by keyword.")
    search_parser.add_argument("query")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    inventory = Inventory(args.db)

    try:
        if args.command == "add":
            inventory.add(
                Item(
                    sku=args.sku,
                    name=args.name,
                    quantity=args.quantity,
                    location=args.location,
                    reorder_level=args.reorder_level,
                )
            )
            print(f"Added {args.sku}.")
        elif args.command == "list":
            items = inventory.low_stock() if args.low else inventory.list_items()
            print(format_items(items))
        elif args.command == "update":
            updated = inventory.update(
                args.sku,
                name=args.name,
                quantity=args.quantity,
                location=args.location,
                reorder_level=args.reorder_level,
            )
            print(f"Updated {updated.sku}.")
        elif args.command == "remove":
            removed = inventory.remove(args.sku)
            print(f"Removed {removed.sku}.")
        elif args.command == "adjust":
            adjusted = inventory.adjust(args.sku, args.delta)
            print(f"Adjusted {adjusted.sku} to {adjusted.quantity}.")
        elif args.command == "search":
            results = inventory.search(args.query)
            print(format_items(results))
    except (ValueError, KeyError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
