from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('', views.home, name='home'),
    path('home/', views.home, name='home_alt'),
    path('profile/', views.profile, name='profile'),
    path('notifications/', views.notifications, name='notifications'),
    
    # API endpoints
    path('api/attendance-chart/', views.attendance_chart_data, name='attendance_chart_data'),
    path('api/employee-distribution/', views.employee_distribution_data, name='employee_distribution_data'),
    path('api/quick-stats/', views.quick_stats, name='quick_stats'),
]
