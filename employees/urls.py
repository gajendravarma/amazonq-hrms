from django.urls import path
from . import views

app_name = 'employees'

urlpatterns = [
    path('', views.employee_list, name='list'),
    path('add/', views.add_employee, name='add'),
    path('<int:pk>/', views.employee_detail, name='detail'),
    path('<int:pk>/edit/', views.edit_employee, name='edit'),
    path('profile/', views.employee_profile, name='profile'),
]
