from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.utils import timezone
from .models import JobRequisition, JobApplication, Candidate, Interview
from employees.models import Employee
from core.models import Department, Location

@login_required
def recruitment_list(request):
    """List job requisitions and recruitment activities"""
    if not (request.user.is_hr_admin or request.user.is_manager):
        messages.error(request, 'You do not have permission to view recruitment data.')
        return redirect('dashboard:home')
    
    # Get job requisitions
    if request.user.is_hr_admin:
        job_requisitions = JobRequisition.objects.all()
    else:
        # Managers can see requisitions for their department
        try:
            employee = request.user.employee_profile
            job_requisitions = JobRequisition.objects.filter(department=employee.department)
        except:
            job_requisitions = JobRequisition.objects.none()
    
    job_requisitions = job_requisitions.select_related('department', 'location', 'requested_by').order_by('-created_at')
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        job_requisitions = job_requisitions.filter(status=status_filter)
    
    department_filter = request.GET.get('department')
    if department_filter:
        job_requisitions = job_requisitions.filter(department_id=department_filter)
    
    # Pagination
    paginator = Paginator(job_requisitions, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    departments = Department.objects.all()
    
    # Get summary statistics
    total_requisitions = job_requisitions.count()
    open_positions = job_requisitions.filter(status='open').count()
    filled_positions = job_requisitions.filter(status='filled').count()
    
    context = {
        'page_obj': page_obj,
        'job_requisitions': page_obj,
        'departments': departments,
        'status_filter': status_filter,
        'department_filter': department_filter,
        'total_requisitions': total_requisitions,
        'open_positions': open_positions,
        'filled_positions': filled_positions,
    }
    
    return render(request, 'recruitment/list.html', context)

@login_required
def add_job_requisition(request):
    """Create new job requisition"""
    if not (request.user.is_hr_admin or request.user.is_manager):
        messages.error(request, 'You do not have permission to create job requisitions.')
        return redirect('recruitment:list')
    
    if request.method == 'POST':
        try:
            # Get form data
            job_title = request.POST.get('job_title')
            department_id = request.POST.get('department')
            location_id = request.POST.get('location')
            positions_count = int(request.POST.get('positions_count', 1))
            employment_type = request.POST.get('employment_type')
            experience_required = request.POST.get('experience_required')
            salary_range_min = request.POST.get('salary_range_min')
            salary_range_max = request.POST.get('salary_range_max')
            job_description = request.POST.get('job_description')
            requirements = request.POST.get('requirements')
            skills_required = request.POST.get('skills_required')
            
            # Create job requisition
            job_requisition = JobRequisition.objects.create(
                job_title=job_title,
                department_id=department_id,
                location_id=location_id,
                positions_count=positions_count,
                employment_type=employment_type,
                experience_required=experience_required,
                salary_range_min=salary_range_min or None,
                salary_range_max=salary_range_max or None,
                job_description=job_description,
                requirements=requirements,
                skills_required=skills_required,
                requested_by=request.user,
                status='draft'
            )
            
            messages.success(request, f'Job requisition "{job_title}" created successfully!')
            return redirect('recruitment:list')
            
        except Exception as e:
            messages.error(request, f'Error creating job requisition: {str(e)}')
    
    # Get form options
    departments = Department.objects.all()
    locations = Location.objects.all()
    
    context = {
        'departments': departments,
        'locations': locations,
    }
    
    return render(request, 'recruitment/add_job_requisition.html', context)

@login_required
def candidate_list(request):
    """List candidates and applications"""
    if not (request.user.is_hr_admin or request.user.is_manager):
        messages.error(request, 'You do not have permission to view candidates.')
        return redirect('dashboard:home')
    
    # Get job applications
    if request.user.is_hr_admin:
        job_applications = JobApplication.objects.all()
    else:
        # Managers can see applications for their department
        try:
            employee = request.user.employee_profile
            job_applications = JobApplication.objects.filter(job_requisition__department=employee.department)
        except:
            job_applications = JobApplication.objects.none()
    
    job_applications = job_applications.select_related(
        'candidate', 'job_requisition__department'
    ).order_by('-applied_date')
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        job_applications = job_applications.filter(status=status_filter)
    
    job_filter = request.GET.get('job')
    if job_filter:
        job_applications = job_applications.filter(job_requisition_id=job_filter)
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        job_applications = job_applications.filter(
            Q(candidate__first_name__icontains=search_query) |
            Q(candidate__last_name__icontains=search_query) |
            Q(candidate__email__icontains=search_query) |
            Q(job_requisition__job_title__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(job_applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    job_requisitions = JobRequisition.objects.filter(status__in=['open', 'on_hold'])
    
    # Get summary statistics
    total_applications = job_applications.count()
    new_applications = job_applications.filter(status='applied').count()
    shortlisted = job_applications.filter(status='shortlisted').count()
    interviewed = job_applications.filter(status='interviewed').count()
    
    context = {
        'page_obj': page_obj,
        'job_applications': page_obj,
        'job_requisitions': job_requisitions,
        'status_filter': status_filter,
        'job_filter': job_filter,
        'search_query': search_query,
        'total_applications': total_applications,
        'new_applications': new_applications,
        'shortlisted': shortlisted,
        'interviewed': interviewed,
    }
    
    return render(request, 'recruitment/candidate_list.html', context)

@login_required
def job_openings(request):
    """Public job openings page"""
    # Get active job requisitions
    job_openings = JobRequisition.objects.filter(
        status='open',
        is_active=True
    ).select_related('department', 'location').order_by('-created_at')
    
    # Filtering
    department_filter = request.GET.get('department')
    if department_filter:
        job_openings = job_openings.filter(department_id=department_filter)
    
    location_filter = request.GET.get('location')
    if location_filter:
        job_openings = job_openings.filter(location_id=location_filter)
    
    employment_type_filter = request.GET.get('employment_type')
    if employment_type_filter:
        job_openings = job_openings.filter(employment_type=employment_type_filter)
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        job_openings = job_openings.filter(
            Q(job_title__icontains=search_query) |
            Q(job_description__icontains=search_query) |
            Q(skills_required__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(job_openings, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    departments = Department.objects.all()
    locations = Location.objects.all()
    
    context = {
        'page_obj': page_obj,
        'job_openings': page_obj,
        'departments': departments,
        'locations': locations,
        'department_filter': department_filter,
        'location_filter': location_filter,
        'employment_type_filter': employment_type_filter,
        'search_query': search_query,
    }
    
    return render(request, 'recruitment/job_openings.html', context)
