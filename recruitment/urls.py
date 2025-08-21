from django.urls import path
from . import views

app_name = 'recruitment'

urlpatterns = [
    path('', views.recruitment_list, name='list'),
    path('job-requisition/add/', views.add_job_requisition, name='job_requisition_add'),
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('job-openings/', views.job_openings, name='job_openings'),
]
