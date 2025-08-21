from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    path('', views.payroll_list, name='list'),
    path('salary-slips/', views.salary_slips, name='salary_slips'),
    path('salary-slip/<int:pk>/download/', views.download_salary_slip, name='download_salary_slip'),
    path('process/', views.process_payroll, name='process'),
]
