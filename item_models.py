"""
Class models for the Lost Item Matching System.

Concepts demonstrated in this file:
  - OOP: the Item parent class
  - Inheritance: LostItem and FoundItem child classes
  - Constructor: __init__() in every class
  - Encapsulation: protected attributes (self._name) with getters/setters
  - Polymorphism: display_details() is overridden in each child class
  - Collections: to_dict()/from_dict() use dictionaries,
    CATEGORIES is a tuple, and reports are stored in lists.
"""

from datetime import date, datetime

from exceptions import InvalidItemError

# A tuple is used because the list of categories is fixed and must
# never change while the app is running.
CATEGORIES = (
    "Electronics",
    "Books & Stationery",
    "ID Cards & Documents",
    "Bags & Wallets",
    "Clothing",
    "Keys",
    "Jewellery & Accessories",
    "Water Bottles",
    "Sports Equipment",
    "Other",
)


class Item:
    """Parent class that holds everything a lost OR found report needs."""

    def __init__(self, item_id, name, category, description, location, date_str):
        self._item_id = item_id          # protected attribute (encapsulation)
        self.name = name                 # setter validates the value
        self.category = category
        self.description = description
        self.location = location
        self.date = date_str             # setter validates the value

    # ---------- simple validation helpers ----------
    def _clean(self, value, field, max_length):
        """Turn raw form input into safe text or raise InvalidItemError."""
        if value is None:
            raise InvalidItemError(f"Please fill in the '{field}' field.")
        text = str(value).strip()
        if not text:
            raise InvalidItemError(f"Please fill in the '{field}' field.")
        if len(text) > max_length:
            raise InvalidItemError(
                f"The '{field}' field is too long (max {max_length} characters)."
            )
        return text

    def _validate_date(self, value):
        """Accept only real dates written as YYYY-MM-DD."""
        text = self._clean(value, "date", 10)
        try:
            parsed = datetime.strptime(text, "%Y-%m-%d").date()
        except ValueError:
            raise InvalidItemError(
                "The date is invalid. Please use the date picker (YYYY-MM-DD)."
            )
        if parsed > date.today():
            raise InvalidItemError("The date cannot be in the future.")
        return parsed.isoformat()

    # ---------- encapsulated properties ----------
    @property
    def item_id(self):
        return self._item_id

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = self._clean(value, "item name", 60)

    @property
    def category(self):
        return self._category

    @category.setter
    def category(self, value):
        text = self._clean(value, "category", 40)
        if text not in CATEGORIES:
            raise InvalidItemError("Please choose a category from the list.")
        self._category = text

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        self._description = self._clean(value, "description", 300)

    @property
    def location(self):
        return self._location

    @location.setter
    def location(self, value):
        self._location = self._clean(value, "location", 80)

    @property
    def date(self):
        return self._date

    @date.setter
    def date(self, value):
        self._date = self._validate_date(value)

    # ---------- conversion helpers (dictionary collection) ----------
    def to_dict(self):
        """Every child class must be able to describe itself as a dictionary
        so the StorageManager can save it as one line of items.txt."""
        raise NotImplementedError("Child classes must implement to_dict()")

    @classmethod
    def from_dict(cls, data):
        """Rebuild the correct child object from a dictionary."""
        if not isinstance(data, dict) or "record_type" not in data:
            raise InvalidItemError("A stored record is corrupted and was skipped.")
        record_type = data["record_type"]
        if record_type == "lost":
            return LostItem.from_dict(data)
        if record_type == "found":
            return FoundItem.from_dict(data)
        raise InvalidItemError("A stored record has an unknown type and was skipped.")

    # ---------- polymorphism ----------
    def display_details(self):
        """Base version — child classes override this method."""
        lines = [
            f"ID: {self._item_id}",
            f"Name: {self._name}",
            f"Category: {self._category}",
            f"Description: {self._description}",
            f"Location: {self._location}",
            f"Date: {self._date}",
        ]
        return "\n".join(lines)

    def __str__(self):
        return f"{self._name} ({self._category}) at {self._location} on {self._date}"


class LostItem(Item):
    """Child class for something a user has LOST and is looking for."""

    def __init__(self, item_id, name, category, description, location, date_str,
                 owner_name=""):
        self.owner_name = str(owner_name).strip()[:60]
        super().__init__(item_id, name, category, description, location, date_str)

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("item_id", "UNKNOWN"),
            data.get("name", ""),
            data.get("category", "Other"),
            data.get("description", ""),
            data.get("location", ""),
            data.get("date", "2000-01-01"),
            data.get("owner_name", ""),
        )

    def to_dict(self):
        return {
            "item_id": self._item_id,
            "record_type": "lost",
            "name": self._name,
            "category": self._category,
            "description": self._description,
            "location": self._location,
            "date": self._date,
            "owner_name": self.owner_name,
        }

    def display_details(self):
        """Polymorphism: the LostItem version of this method."""
        header = "LOST REPORT"
        base = super().display_details()
        owner = f"Reported by: {self.owner_name or 'Anonymous'}"
        return f"[{header}]\n{base}\n{owner}"


class FoundItem(Item):
    """Child class for something a user has FOUND and handed in."""

    def __init__(self, item_id, name, category, description, location, date_str,
                 finder_name="", current_place=""):
        self.finder_name = str(finder_name).strip()[:60]
        self.current_place = str(current_place).strip()[:80]
        super().__init__(item_id, name, category, description, location, date_str)

    @classmethod
    def from_dict(cls, data):
        return cls(
            data.get("item_id", "UNKNOWN"),
            data.get("name", ""),
            data.get("category", "Other"),
            data.get("description", ""),
            data.get("location", ""),
            data.get("date", "2000-01-01"),
            data.get("finder_name", ""),
            data.get("current_place", ""),
        )

    def to_dict(self):
        return {
            "item_id": self._item_id,
            "record_type": "found",
            "name": self._name,
            "category": self._category,
            "description": self._description,
            "location": self._location,
            "date": self._date,
            "finder_name": self.finder_name,
            "current_place": self.current_place,
        }

    def display_details(self):
        """Polymorphism: the FoundItem version of this method."""
        header = "FOUND REPORT"
        base = super().display_details()
        extra = f"Found by: {self.finder_name or 'Anonymous'} | Held at: {self.current_place or 'Not specified'}"
        return f"[{header}]\n{base}\n{extra}"
