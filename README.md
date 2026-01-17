# Inventory Tracker

A simple JSON-backed inventory tracker with a CLI for common stock operations.

## Usage

```bash
python inventory_tracker.py add SKU001 "Widget" 25 "Aisle 1" 5
python inventory_tracker.py add SKU002 "Gadget" 8 "Aisle 2" 10
python inventory_tracker.py list
python inventory_tracker.py list --low
python inventory_tracker.py update SKU001 --quantity 30 --location "Aisle 3"
python inventory_tracker.py adjust SKU002 -3
python inventory_tracker.py search widget
python inventory_tracker.py remove SKU002
```

## Database file

By default, the CLI stores data in `inventory.json` in the current directory. Use `--db` to
customize the path:

```bash
python inventory_tracker.py --db data/inventory.json list
```
