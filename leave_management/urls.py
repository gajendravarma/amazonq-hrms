from django.urls import path
from . import views

app_name = 'leave_management'

urlpatterns = [
    path('', views.leave_list, name='list'),
    path('apply/', views.apply_leave, name='apply'),
    path('balance/', views.leave_balance, name='balance'),
    path('pending-approvals/', views.pending_approvals, name='pending_approvals'),
    path('approve/<int:pk>/', views.approve_leave, name='approve_leave'),
]
