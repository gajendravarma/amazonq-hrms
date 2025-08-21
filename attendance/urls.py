from django.urls import path
from . import views, api_views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_list, name='list'),
    path('mark/', views.mark_attendance, name='mark'),
    path('regularize/', views.regularize_attendance, name='regularize'),
    path('regularization-request/', views.regularization_request, name='regularization_request'),
    path('report/', views.attendance_report, name='report'),
    path('overtime/', views.overtime_request, name='overtime_request'),
    path('location-tracking/', views.location_tracking, name='location_tracking'),
    path('history/', views.attendance_list, name='history'),  # Alias for history
    
    # API endpoints
    path('api/mark/', api_views.mark_attendance_api, name='mark_api'),
    path('api/status/', api_views.get_attendance_status, name='status_api'),
]
