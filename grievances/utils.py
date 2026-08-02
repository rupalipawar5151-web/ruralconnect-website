"""
utils.py

This file holds shared helper logic used across the grievances app —
things like category-to-department mapping, priority rules, and
other small reusable functions. Keeping these separate from views.py
and forms.py keeps each file focused on one responsibility.
"""

# This dictionary is the single source of truth for:
#   1. Which government department handles each grievance category
#   2. The default/base priority level for that category
#
# Key   = category name (must match the value used in forms.py's GRIEVANCE_CATEGORIES)
# Value = a nested dictionary with 'department' and 'base_priority'
CATEGORY_DEPARTMENT_MAP = {
    'Water Supply': {
        'department': 'Public Health Engineering Dept.',
        'base_priority': 'High',
    },
    'Electricity': {
        'department': 'State Electricity Board',
        'base_priority': 'High',
    },
    'Health & Sanitation': {
        'department': 'District Health Dept.',
        'base_priority': 'High',
    },
    'Roads & Infrastructure': {
        'department': 'Rural Development Dept.',
        'base_priority': 'Medium',
    },
    'Education': {
        'department': 'Education Dept.',
        'base_priority': 'Medium',
    },
    'Land Dispute': {
        'department': 'Revenue Dept.',
        'base_priority': 'Medium',
    },
    'Corruption': {
        'department': 'Vigilance Cell',
        'base_priority': 'Medium',
    },
    'Other': {
        'department': 'General Administration',
        'base_priority': 'Low',
    },
}


def get_department_for_category(category):
    """
    Looks up which department handles a given grievance category.

    Parameters:
        category (str): the grievance category, e.g. "Water Supply"

    Returns:
        str: the name of the responsible department

    Raises:
        KeyError: if the category doesn't exist in our mapping
                  (we'll replace this with a proper custom exception in Step 13)
    """
    category_info = CATEGORY_DEPARTMENT_MAP[category]
    return category_info['department']


def get_base_priority_for_category(category):
    """
    Looks up the default priority level for a given grievance category.

    Parameters:
        category (str): the grievance category

    Returns:
        str: 'High', 'Medium', or 'Low'
    """
    category_info = CATEGORY_DEPARTMENT_MAP[category]
    return category_info['base_priority']


# A list of keywords that indicate urgency, regardless of category.
# If any of these appear in the grievance description, we escalate
# the priority to 'High' automatically.
URGENT_KEYWORDS = [
    'urgent',
    'emergency',
    'no water',
    'leak',
    'danger',
    'injury',
    'fire',
]


def determine_priority(category, description):
    """
    Decides the priority level for a grievance, based on:
      1. Whether the description contains any urgent keywords
      2. Otherwise, the category's default base priority

    Parameters:
        category (str): the grievance category
        description (str): the villager's description of the issue

    Returns:
        str: 'High', 'Medium', or 'Low'
    """
    # Convert to lowercase so our keyword check isn't case-sensitive.
    description_lower = description.lower()

    # This checks if ANY keyword in our list appears anywhere inside the description.
    contains_urgent_keyword = any(
        keyword in description_lower for keyword in URGENT_KEYWORDS
    )

    if contains_urgent_keyword:
        # Urgent language always wins, no matter what category this is.
        return 'High'
    else:
        # No urgent keywords found — fall back to the category's normal priority.
        return get_base_priority_for_category(category)