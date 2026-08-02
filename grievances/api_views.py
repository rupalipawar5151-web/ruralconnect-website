"""
REST API endpoints for RuralConnect, built with Django REST Framework.
These return JSON, which our existing script.js will call using fetch().
"""

import datetime
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from grievances.forms import GrievanceForm
from grievances.utils import get_department_for_category, determine_priority
from grievances.exceptions import MissingCategoryError
from grievances.mongo_crud import (
    insert_grievance,
    get_all_grievances,
    get_grievance_by_ticket_id,
    find_grievances_by_mobile,
    update_grievance_status,
    aggregate_by_category,
    aggregate_by_status,
)

# Keeps track of the last used ticket number, so each new grievance gets
# a unique, increasing ID like RC-2026-1042.
_ticket_counter = {"value": 1041}


def _generate_ticket_id():
    _ticket_counter["value"] += 1
    year = datetime.datetime.now().year
    return f"RC-{year}-{_ticket_counter['value']}"


def _serialize_grievance(doc):
    """
    Converts a MongoDB document into a plain JSON-friendly dictionary.
    MongoDB's ObjectId and datetime objects aren't JSON-serializable by
    default, so we convert them to strings here.
    """
    return {
        "ticket_id": doc.get("ticket_id"),
        "full_name": doc.get("full_name"),
        "village_name": doc.get("village_name"),
        "mobile_number": doc.get("mobile_number"),
        "category": doc.get("category"),
        "description": doc.get("description"),
        "department": doc.get("department"),
        "priority": doc.get("priority"),
        "status": doc.get("status"),
        "submission_date": doc.get("submission_date").isoformat() if doc.get("submission_date") else None,
        "resolution_date": doc.get("resolution_date").isoformat() if doc.get("resolution_date") else None,
    }


@api_view(['POST'])
def submit_grievance_api(request):
    """
    POST /api/grievances/submit/
    Body: { full_name, village_name, mobile_number, category, description }
    """
    form = GrievanceForm(request.data)

    if not form.is_valid():
        # form.errors is a dict of field -> list of error messages
        return Response({"errors": form.errors}, status=status.HTTP_400_BAD_REQUEST)

    cleaned = form.cleaned_data

    try:
        department = get_department_for_category(cleaned['category'])
    except KeyError:
        raise MissingCategoryError(cleaned['category'])

    priority = determine_priority(cleaned['category'], cleaned['description'])
    ticket_id = _generate_ticket_id()

    grievance_doc = {
        "ticket_id": ticket_id,
        "full_name": cleaned['full_name'],
        "village_name": cleaned['village_name'],
        "mobile_number": cleaned['mobile_number'],
        "category": cleaned['category'],
        "description": cleaned['description'],
        "department": department,
        "priority": priority,
        "status": "Pending",
        "submission_date": datetime.datetime.now(),
        "resolution_date": None,
    }

    insert_grievance(grievance_doc)

    return Response(_serialize_grievance(grievance_doc), status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_grievances_api(request):
    """GET /api/grievances/  -> returns every grievance"""
    docs = get_all_grievances()
    return Response([_serialize_grievance(d) for d in docs])


@api_view(['GET'])
def track_grievance_api(request):
    """
    GET /api/grievances/track/?ticket_id=RC-2026-1042
    GET /api/grievances/track/?mobile=9876543210
    """
    ticket_id = request.query_params.get('ticket_id')
    mobile = request.query_params.get('mobile')

    if ticket_id:
        doc = get_grievance_by_ticket_id(ticket_id)
        if not doc:
            return Response({"detail": "No grievance found for this ticket ID."}, status=status.HTTP_404_NOT_FOUND)
        return Response([_serialize_grievance(doc)])

    if mobile:
        docs = find_grievances_by_mobile(mobile)
        return Response([_serialize_grievance(d) for d in docs])

    return Response({"detail": "Provide ticket_id or mobile as a query parameter."}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def resolve_grievance_api(request, ticket_id):
    """POST /api/grievances/<ticket_id>/resolve/"""
    doc = get_grievance_by_ticket_id(ticket_id)
    if not doc:
        return Response({"detail": "Ticket not found."}, status=status.HTTP_404_NOT_FOUND)

    update_grievance_status(ticket_id, "Resolved", datetime.datetime.now())
    updated_doc = get_grievance_by_ticket_id(ticket_id)
    return Response(_serialize_grievance(updated_doc))


@api_view(['GET'])
def aggregate_api(request):
    """GET /api/grievances/aggregate/  -> category + status counts"""
    category_counts = {item['_id']: item['count'] for item in aggregate_by_category()}
    status_counts = {item['_id']: item['count'] for item in aggregate_by_status()}
    return Response({
        "by_category": category_counts,
        "by_status": status_counts,
    })