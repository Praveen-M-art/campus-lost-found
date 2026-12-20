"""
Custom exceptions for the Lost Item Matching System.

A custom exception is a class that inherits from the built-in
Exception class. This lets the rest of the code raise and catch
errors that carry a meaning specific to our application.
"""


class LostItemSystemError(Exception):
    """Parent class for all custom exceptions in this application."""

    def __init__(self, message="Something went wrong in the application."):
        super().__init__(message)


class InvalidItemError(LostItemSystemError):
    """Raised when a user submits form data that is empty or invalid."""

    def __init__(self, message="The item details entered are not valid."):
        super().__init__(message)


class ItemNotFoundError(LostItemSystemError):
    """Raised when trying to read or delete an item that does not exist."""

    def __init__(self, item_id, message=None):
        if message is None:
            message = f"No report found with item ID '{item_id}'."
        super().__init__(message)
        self.item_id = item_id


class StorageError(LostItemSystemError):
    """Raised when items.txt is missing, unreadable or contains corrupted data."""

    def __init__(self, message="The storage file could not be read or is corrupted."):
        super().__init__(message)
