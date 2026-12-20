from datetime import date, datetime
from exceptions import InvalidItemError


CATEGORIES = (
    "Electronics",
    "Documents",
    "Clothing",
    "Bags",
    "Accessories",
    "Books",
    "Keys",
    "Other",
)


class Item:
    def __init__(
        self,
        item_id,
        name,
        category,
        description,
        location,
        date_str,
        image_url="",
    ):
        self._item_id = item_id
        self.name = name
        self.category = category
        self.description = description
        self.location = location
        self.date = date_str
        self.image_url = image_url

    @property
    def item_id(self):
        return self._item_id

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        value = str(value).strip()
        if not value:
            raise InvalidItemError("Item name cannot be empty.")
        self._name = value

    @property
    def category(self):
        return self._category

    @category.setter
    def category(self, value):
        value = str(value).strip()
        if value not in CATEGORIES:
            raise InvalidItemError("Please select a valid category.")
        self._category = value

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        value = str(value).strip()
        if not value:
            raise InvalidItemError("Description cannot be empty.")
        self._description = value

    @property
    def location(self):
        return self._location

    @location.setter
    def location(self, value):
        value = str(value).strip()
        if not value:
            raise InvalidItemError("Location cannot be empty.")
        self._location = value

    @property
    def date(self):
        return self._date

    @date.setter
    def date(self, value):
        try:
            if isinstance(value, date):
                parsed_date = value
            else:
                parsed_date = datetime.strptime(
                    str(value), "%Y-%m-%d"
                ).date()
            self._date = parsed_date.isoformat()
        except (ValueError, TypeError):
            raise InvalidItemError("Please enter a valid date.")

    @property
    def image_url(self):
        return self._image_url

    @image_url.setter
    def image_url(self, value):
        self._image_url = str(value or "").strip()

    def to_dict(self):
        raise NotImplementedError

    @staticmethod
    def from_dict(data):
        record_type = data.get("record_type")

        if record_type == "lost":
            return LostItem.from_dict(data)
        elif record_type == "found":
            return FoundItem.from_dict(data)

        raise InvalidItemError("Unknown item record type.")


class LostItem(Item):
    def __init__(
        self,
        item_id,
        name,
        category,
        description,
        location,
        date_str,
        owner_name="",
        image_url="",
    ):
        super().__init__(
            item_id,
            name,
            category,
            description,
            location,
            date_str,
            image_url,
        )
        self.owner_name = str(owner_name).strip()

    @classmethod
    def from_dict(cls, data):
        return cls(
            item_id=data["item_id"],
            name=data["name"],
            category=data["category"],
            description=data["description"],
            location=data["location"],
            date_str=data["date"],
            owner_name=data.get("owner_name", ""),
            image_url=data.get("image_url", ""),
        )

    def to_dict(self):
        return {
            "item_id": self.item_id,
            "record_type": "lost",
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "location": self.location,
            "date": self.date,
            "owner_name": self.owner_name,
            "image_url": self.image_url,
        }

    def display_details(self):
        return (
            f"Lost Item: {self.name}\n"
            f"Category: {self.category}\n"
            f"Description: {self.description}\n"
            f"Location: {self.location}\n"
            f"Date: {self.date}\n"
            f"Owner: {self.owner_name}"
        )


class FoundItem(Item):
    def __init__(
        self,
        item_id,
        name,
        category,
        description,
        location,
        date_str,
        finder_name="",
        current_place="",
        image_url="",
    ):
        super().__init__(
            item_id,
            name,
            category,
            description,
            location,
            date_str,
            image_url,
        )
        self.finder_name = str(finder_name).strip()
        self.current_place = str(current_place).strip()

    @classmethod
    def from_dict(cls, data):
        return cls(
            item_id=data["item_id"],
            name=data["name"],
            category=data["category"],
            description=data["description"],
            location=data["location"],
            date_str=data["date"],
            finder_name=data.get("finder_name", ""),
            current_place=data.get("current_place", ""),
            image_url=data.get("image_url", ""),
        )

    def to_dict(self):
        return {
            "item_id": self.item_id,
            "record_type": "found",
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "location": self.location,
            "date": self.date,
            "finder_name": self.finder_name,
            "current_place": self.current_place,
            "image_url": self.image_url,
        }

    def display_details(self):
        return (
            f"Found Item: {self.name}\n"
            f"Category: {self.category}\n"
            f"Description: {self.description}\n"
            f"Location: {self.location}\n"
            f"Date: {self.date}\n"
            f"Finder: {self.finder_name}\n"
            f"Current Place: {self.current_place}"
        )
