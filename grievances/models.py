from django.db import models

"""
Core OOP classes for RuralConnect: Grievance, Officer, ResolutionTracker.
Note: these are plain Python classes, NOT Django ORM models —
our real storage is MongoDB (Step 16+), not Django's SQL database.
"""

import datetime
from grievances.utils import get_department_for_category, determine_priority
from grievances.exceptions import MissingCategoryError
from grievances.utils import CATEGORY_DEPARTMENT_MAP
from grievances.notifications import notify


class Grievance:
    """Represents a single villager's grievance/complaint."""

    def __init__(self, ticket_id, full_name, village_name, mobile_number, category, description):
        if category not in CATEGORY_DEPARTMENT_MAP:
            raise MissingCategoryError(category)

        self.ticket_id = ticket_id
        self.full_name = full_name
        self.village_name = village_name
        self.mobile_number = mobile_number
        self.category = category
        self.description = description

        self.department = get_department_for_category(category)
        self.priority = determine_priority(category, description)
        self.status = "Pending"

        # datetime.now() records the exact moment this grievance was created
        self.submission_date = datetime.datetime.now()
        self.resolution_date = None
        self.assigned_officer = None

    def resolve(self, officer_name=None):
        """Marks this grievance as resolved and records the resolution date."""
        self.status = "Resolved"
        self.resolution_date = datetime.datetime.now()
        self.assigned_officer = officer_name
        notify(f"Ticket {self.ticket_id} marked Resolved.")

    def resolution_days(self):
        """Returns how many days it took to resolve, or None if still pending."""
        if not self.resolution_date:
            return None
        return (self.resolution_date - self.submission_date).days


class Officer:
    """Represents a government officer handling grievances."""
    def __init__(self, name, department):
        self.name = name
        self.department = department


class ResolutionTracker:
    """Manages the full list of grievances and provides lookups/aggregation."""

    def __init__(self):
        self.grievances = []  # a Python LIST holding all Grievance objects

    def add(self, grievance):
        self.grievances.append(grievance)
        notify(f"Ticket {grievance.ticket_id} received.")

    def get_pending(self):
        # List comprehension: filters the list down to only Pending grievances
        return [g for g in self.grievances if g.status == "Pending"]

    def get_resolved(self):
        return [g for g in self.grievances if g.status == "Resolved"]

    def find_by_id(self, ticket_id):
        for g in self.grievances:
            if g.ticket_id == ticket_id:
                return g
        return None

    def aggregate_by_category(self):
        """Returns a dict like {'Water Supply': 3, 'Electricity': 1, ...}"""
        counts = {}
        for g in self.grievances:
            counts[g.category] = counts.get(g.category, 0) + 1
        return counts

    def aggregate_by_status(self):
        """Returns a dict like {'Pending': 4, 'Resolved': 2}"""
        counts = {"Pending": 0, "Resolved": 0}
        for g in self.grievances:
            counts[g.status] = counts.get(g.status, 0) + 1
        return counts
