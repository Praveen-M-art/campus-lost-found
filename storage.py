"""
File handling layer for the Lost Item Matching System.

All records are stored permanently in items.txt. Each line is a
single JSON dictionary, e.g.:

{"item_id": "L-20261219-001", "record_type": "lost", ...}

Concepts demonstrated here:
  - File handling: reading and appending to a real text file
  - Exception handling: try / except / else / finally
  - Custom exceptions: StorageError, InvalidItemError, ItemNotFoundError
  - Collections: lists of dictionaries
"""

import json
import os
from datetime import datetime

from exceptions import InvalidItemError, ItemNotFoundError, StorageError
from item_models import Item, LostItem, FoundItem

STORAGE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "items.txt")


class StorageManager:
    """Reads, writes, searches and deletes records in items.txt."""

    def __init__(self, filepath=STORAGE_FILE):
        self._filepath = filepath

    @property
    def filepath(self):
        return self._filepath

    def _ensure_file_exists(self):
        """Create the storage file on first use so the app never crashes
        when items.txt has not been created yet."""
        try:
            with open(self._filepath, "a", encoding="utf-8"):
                pass
        except OSError as exc:
            raise StorageError(
                "The storage file could not be created. Check folder permissions."
            ) from exc

    def _next_id(self, record_type):
        """Build a readable unique id like L-20261219-001 (lost)
        or F-20261219-001 (found)."""
        prefix = "L" if record_type == "lost" else "F"
        stamp = datetime.now().strftime("%Y%m%d")
        existing = self.get_all()
        number = 1
        for item in existing:
            if item.item_id.startswith(f"{prefix}-{stamp}-"):
                try:
                    number = max(number, int(item.item_id.split("-")[-1]) + 1)
                except ValueError:
                    continue
        return f"{prefix}-{stamp}-{number:03d}"

    # ------------------------------------------------------------------
    # CREATE
    # ------------------------------------------------------------------
    def save(self, item):
        """Append one item object to items.txt as one JSON line."""
        self._ensure_file_exists()
        try:
            with open(self._filepath, "a", encoding="utf-8") as file:
                file.write(json.dumps(item.to_dict(), ensure_ascii=False) + "\n")
        except OSError as exc:
            raise StorageError(
                "The report could not be saved. Please try again."
            ) from exc
        return item

   def add_lost(
    self, name, category, description, location,
    date_str, owner_name="", image_url=""
):
    item = LostItem(
        item_id=self._next_id("L"),
        name=name,
        category=category,
        description=description,
        location=location,
        date_str=date_str,
        owner_name=owner_name,
        image_url=image_url,
    )
    self.save(item)
    return item

    def add_found(
    self, name, category, description, location,
    date_str, finder_name="", current_place="", image_url=""
):
    item = FoundItem(
        item_id=self._next_id("F"),
        name=name,
        category=category,
        description=description,
        location=location,
        date_str=date_str,
        finder_name=finder_name,
        current_place=current_place,
        image_url=image_url,
    )
    self.save(item)
    return item
    # ------------------------------------------------------------------
    # READ
    # ------------------------------------------------------------------
    def get_all(self):
        """Return a list of Item objects read from disk.
        Corrupted lines are skipped and reported through StorageError stats."""
        self._ensure_file_exists()
        items = []
        corrupted = 0
        try:
            with open(self._filepath, "r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        items.append(Item.from_dict(data))
                    except (json.JSONDecodeError, InvalidItemError):
                        corrupted += 1
        except OSError as exc:
            raise StorageError(
                "The storage file could not be opened. Please check that items.txt exists."
            ) from exc
        return items

    def get_corrupted_count(self):
        """Count how many lines cannot be read (used to warn the user)."""
        self._ensure_file_exists()
        corrupted = 0
        try:
            with open(self._filepath, "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        Item.from_dict(data)
                    except (json.JSONDecodeError, InvalidItemError):
                        corrupted += 1
        except OSError as exc:
            raise StorageError("The storage file could not be opened.") from exc
        return corrupted

    def get_by_id(self, item_id):
        """Find one item by its id or raise ItemNotFoundError."""
        for item in self.get_all():
            if item.item_id == item_id:
                return item
        raise ItemNotFoundError(item_id)

    def search(self, query, record_type="all"):
        """Search by item name OR location (case-insensitive)."""
        query = (query or "").strip().lower()
        results = []
        for item in self.get_all():
            if record_type != "all" and item.to_dict()["record_type"] != record_type:
                continue
            if not query:
                results.append(item)
                continue
            if query in item.name.lower() or query in item.location.lower():
                results.append(item)
        return results

    # ------------------------------------------------------------------
    # UPDATE / DELETE
    # ------------------------------------------------------------------
    def _rewrite(self, items):
        """Replace the whole file with the given list of item objects."""
        try:
            with open(self._filepath, "w", encoding="utf-8") as file:
                for item in items:
                    file.write(json.dumps(item.to_dict(), ensure_ascii=False) + "\n")
        except OSError as exc:
            raise StorageError(
                "The storage file could not be updated. Please try again."
            ) from exc

    def delete(self, item_id):
        """Remove the record with this id, or raise ItemNotFoundError."""
        items = self.get_all()
        remaining = [item for item in items if item.item_id != item_id]
        if len(remaining) == len(items):
            raise ItemNotFoundError(item_id)
        self._rewrite(remaining)
        return True

    def delete_corrupted_lines(self):
        """Remove unreadable lines so the storage file is clean again."""
        self._ensure_file_exists()
        kept = []
        removed = 0
        try:
            with open(self._filepath, "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        Item.from_dict(data)
                        kept.append(json.dumps(data, ensure_ascii=False))
                    except (json.JSONDecodeError, InvalidItemError):
                        removed += 1
            with open(self._filepath, "w", encoding="utf-8") as file:
                for entry in kept:
                    file.write(entry + "\n")
        except OSError as exc:
            raise StorageError("The storage file could not be repaired.") from exc
        return removed

    # ------------------------------------------------------------------
    # COUNTS for the dashboard
    # ------------------------------------------------------------------
    def counts(self):
        items = self.get_all()
        lost = [item for item in items if isinstance(item, LostItem)]
        found = [item for item in items if isinstance(item, FoundItem)]
        return {"lost": len(lost), "found": len(found), "total": len(items)}
