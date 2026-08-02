"""
CRUD (Create, Read, Update, Delete) operations for grievances stored in MongoDB.
"""

from grievances.mongo_client import grievances_collection


def insert_grievance(grievance_dict):
    """CREATE: inserts a new grievance document into MongoDB."""
    result = grievances_collection.insert_one(grievance_dict)
    return result.inserted_id


def get_all_grievances():
    """READ: returns every grievance document as a list."""
    return list(grievances_collection.find())


def get_grievance_by_ticket_id(ticket_id):
    """READ: finds a single grievance by its ticket_id field."""
    return grievances_collection.find_one({"ticket_id": ticket_id})


def find_grievances_by_mobile(mobile_number):
    """READ: finds all grievances submitted with a given mobile number."""
    return list(grievances_collection.find({"mobile_number": mobile_number}))


def update_grievance_status(ticket_id, new_status, resolution_date=None):
    """UPDATE: changes a grievance's status (e.g., to 'Resolved')."""
    update_fields = {"status": new_status}
    if resolution_date:
        update_fields["resolution_date"] = resolution_date

    result = grievances_collection.update_one(
        {"ticket_id": ticket_id},
        {"$set": update_fields}
    )
    return result.modified_count


def delete_grievance(ticket_id):
    """DELETE: removes a grievance document."""
    result = grievances_collection.delete_one({"ticket_id": ticket_id})
    return result.deleted_count


def aggregate_by_category():
    """Returns counts grouped by category, e.g. [{'_id': 'Water Supply', 'count': 3}, ...]"""
    pipeline = [
        {"$group": {"_id": "$category", "count": {"$sum": 1}}}
    ]
    return list(grievances_collection.aggregate(pipeline))


def aggregate_by_status():
    """Returns counts grouped by status, e.g. [{'_id': 'Pending', 'count': 4}, ...]"""
    pipeline = [
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    return list(grievances_collection.aggregate(pipeline))