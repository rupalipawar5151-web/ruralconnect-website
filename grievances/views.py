from django.shortcuts import render
from grievances.mongo_crud import (
    get_all_grievances,
    aggregate_by_category,
    aggregate_by_status,
    get_grievance_by_ticket_id,
    find_grievances_by_mobile,
)


def home_view(request):
    """Renders the main single-page RuralConnect app (Home/Submit/Track/Dashboard tabs)."""
    return render(request, 'grievances/ruralconnect.html')


def dashboard_data_view(request):
    """
    Temporary debug view to confirm MongoDB data reaches Django's template layer.
    Will be replaced by a proper JSON API in Step 21.
    """
    all_grievances = get_all_grievances()
    raw_category_counts = aggregate_by_category()
    raw_status_counts = aggregate_by_status()

    # MongoDB's aggregation returns each group as {'_id': 'value', 'count': N}.
    # Django templates can't read keys starting with an underscore,
    # so we rebuild these lists with a cleaner key name: 'label'.
    category_counts = [
        {'label': item['_id'], 'count': item['count']}
        for item in raw_category_counts
    ]
    status_counts = [
        {'label': item['_id'], 'count': item['count']}
        for item in raw_status_counts
    ]

    context = {
        'grievances': all_grievances,
        'category_counts': category_counts,
        'status_counts': status_counts,
    }
    return render(request, 'grievances/dashboard_debug.html', context)


def track_debug_view(request):
    """
    Temporary debug view to test ticket/mobile lookup.
    Usage: /track-debug/?ticket_id=RC-2001  OR  /track-debug/?mobile=9876543210
    """
    ticket_id = request.GET.get('ticket_id')
    mobile = request.GET.get('mobile')

    result_grievance = None
    result_list = []

    if ticket_id:
        result_grievance = get_grievance_by_ticket_id(ticket_id)
    elif mobile:
        result_list = find_grievances_by_mobile(mobile)

    context = {
        'result_grievance': result_grievance,
        'result_list': result_list,
    }
    return render(request, 'grievances/track_debug.html', context)