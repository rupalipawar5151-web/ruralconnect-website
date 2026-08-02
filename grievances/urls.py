from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    # Page views
    path('', views.home_view, name='home'),
    path('dashboard-debug/', views.dashboard_data_view, name='dashboard_debug'),
    path('track-debug/', views.track_debug_view, name='track_debug'),

    # API endpoints
    path('api/grievances/submit/', api_views.submit_grievance_api, name='api_submit'),
    path('api/grievances/', api_views.list_grievances_api, name='api_list'),
    path('api/grievances/track/', api_views.track_grievance_api, name='api_track'),
    path('api/grievances/<str:ticket_id>/resolve/', api_views.resolve_grievance_api, name='api_resolve'),
    path('api/grievances/aggregate/', api_views.aggregate_api, name='api_aggregate'),
]