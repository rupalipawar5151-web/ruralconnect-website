"""
Custom exceptions for the grievances app.
Using our own exception classes (instead of generic KeyError) gives
clearer, more meaningful error messages elsewhere in the code.
"""

class MissingCategoryError(Exception):
    """Raised when a grievance is submitted with a category we don't recognize."""
    def __init__(self, category):
        self.category = category
        message = f"'{category}' is not a recognised grievance category."
        super().__init__(message)