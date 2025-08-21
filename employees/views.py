from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from .models import Employee, EmployeeDocument, EmployeeEducation, EmployeeExperience, EmployeeSkill
from accounts.models import User
from core.models import Department, Location, Designation

@login_required
def employee_list(request):
    """List all employees with search and filter"""
    employees = Employee.objects.filter(employment_status='active').select_related(
        'user', 'department', 'location', 'designation'
    )
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        employees = employees.filter(
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query) |
            Q(employee_id__icontains=search_query) |
            Q(user__email__icontains=search_query)
        )
    
    # Filter by department
    department_filter = request.GET.get('department', '')
    if department_filter:
        employees = employees.filter(department_id=department_filter)
    
    # Filter by location
    location_filter = request.GET.get('location', '')
    if location_filter:
        employees = employees.filter(location_id=location_filter)
    
    # Pagination
    paginator = Paginator(employees, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    departments = Department.objects.filter(is_active=True)
    locations = Location.objects.filter(is_active=True)
    
    context = {
        'page_obj': page_obj,
        'employees': page_obj,
        'search_query': search_query,
        'departments': departments,
        'locations': locations,
        'department_filter': department_filter,
        'location_filter': location_filter,
    }
    
    return render(request, 'employees/list.html', context)

@login_required
def employee_detail(request, pk):
    """Employee detail view"""
    employee = get_object_or_404(Employee, pk=pk)
    
    # Check permissions
    if not request.user.is_hr_admin and request.user != employee.user:
        messages.error(request, 'You do not have permission to view this employee.')
        return redirect('employees:list')
    
    # Get related data
    documents = employee.documents.all()
    education = employee.education.all()
    experience = employee.experience.all()
    skills = employee.skills.all()
    
    context = {
        'employee': employee,
        'documents': documents,
        'education': education,
        'experience': experience,
        'skills': skills,
    }
    
    return render(request, 'employees/detail.html', context)

@login_required
def add_employee(request):
    """Add new employee"""
    if not request.user.is_hr_admin:
        messages.error(request, 'You do not have permission to add employees.')
        return redirect('employees:list')
    
    if request.method == 'POST':
        try:
            # Create user account
            user = User.objects.create_user(
                username=request.POST.get('username'),
                email=request.POST.get('email'),
                password=request.POST.get('password', 'employee123'),
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                role='employee',
                employee_id=request.POST.get('employee_id'),
                phone_number=request.POST.get('phone_number', ''),
            )
            
            # Create employee profile
            employee = Employee.objects.create(
                user=user,
                employee_id=request.POST.get('employee_id'),
                date_of_joining=request.POST.get('date_of_joining'),
                employment_type=request.POST.get('employment_type', 'permanent'),
                designation_id=request.POST.get('designation'),
                department_id=request.POST.get('department'),
                location_id=request.POST.get('location'),
                current_salary=request.POST.get('current_salary', 0),
            )
            
            messages.success(request, f'Employee {employee.employee_id} added successfully!')
            return redirect('employees:detail', pk=employee.pk)
            
        except Exception as e:
            messages.error(request, f'Error adding employee: {str(e)}')
    
    # Get form data
    departments = Department.objects.filter(is_active=True)
    locations = Location.objects.filter(is_active=True)
    designations = Designation.objects.filter(is_active=True)
    
    context = {
        'departments': departments,
        'locations': locations,
        'designations': designations,
    }
    
    return render(request, 'employees/add.html', context)

@login_required
def edit_employee(request, pk):
    """Edit employee details"""
    employee = get_object_or_404(Employee, pk=pk)
    
    if not request.user.is_hr_admin:
        messages.error(request, 'You do not have permission to edit employees.')
        return redirect('employees:detail', pk=pk)
    
    if request.method == 'POST':
        try:
            # Update user details
            user = employee.user
            user.first_name = request.POST.get('first_name')
            user.last_name = request.POST.get('last_name')
            user.email = request.POST.get('email')
            user.phone_number = request.POST.get('phone_number', '')
            user.save()
            
            # Update employee details
            employee.employment_type = request.POST.get('employment_type')
            employee.designation_id = request.POST.get('designation')
            employee.department_id = request.POST.get('department')
            employee.location_id = request.POST.get('location')
            employee.current_salary = request.POST.get('current_salary', 0)
            employee.save()
            
            messages.success(request, 'Employee updated successfully!')
            return redirect('employees:detail', pk=pk)
            
        except Exception as e:
            messages.error(request, f'Error updating employee: {str(e)}')
    
    # Get form data
    departments = Department.objects.filter(is_active=True)
    locations = Location.objects.filter(is_active=True)
    designations = Designation.objects.filter(is_active=True)
    
    context = {
        'employee': employee,
        'departments': departments,
        'locations': locations,
        'designations': designations,
    }
    
    return render(request, 'employees/edit.html', context)

@login_required
def employee_profile(request):
    """Employee's own profile view"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    # Get related data
    documents = employee.documents.all()
    education = employee.education.all()
    experience = employee.experience.all()
    skills = employee.skills.all()
    
    context = {
        'employee': employee,
        'documents': documents,
        'education': education,
        'experience': experience,
        'skills': skills,
        'is_own_profile': True,
    }
    
    return render(request, 'employees/profile.html', context)
