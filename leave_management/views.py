from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, date, timedelta
from .models import LeaveType, LeaveBalance, LeaveApplication, LeaveEncashment
from employees.models import Employee

@login_required
def leave_list(request):
    """List leave applications"""
    try:
        current_employee = request.user.employee_profile
    except:
        current_employee = None
    
    # Base queryset
    if request.user.is_hr_admin:
        leave_applications = LeaveApplication.objects.all()
    elif request.user.is_manager and current_employee:
        # Managers can see their team's leaves and their own
        team_employees = Employee.objects.filter(reporting_manager=request.user)
        leave_applications = LeaveApplication.objects.filter(
            Q(employee__in=team_employees) | Q(employee=current_employee)
        )
    elif current_employee:
        leave_applications = LeaveApplication.objects.filter(employee=current_employee)
    else:
        leave_applications = LeaveApplication.objects.none()
    
    leave_applications = leave_applications.select_related(
        'employee__user', 'leave_type', 'reporting_manager'
    )
    
    # Filtering
    status_filter = request.GET.get('status')
    if status_filter:
        leave_applications = leave_applications.filter(status=status_filter)
    
    leave_type_filter = request.GET.get('leave_type')
    if leave_type_filter:
        leave_applications = leave_applications.filter(leave_type_id=leave_type_filter)
    
    employee_filter = request.GET.get('employee')
    if employee_filter and (request.user.is_hr_admin or request.user.is_manager):
        leave_applications = leave_applications.filter(employee_id=employee_filter)
    
    # Order by creation date (newest first)
    leave_applications = leave_applications.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(leave_applications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    leave_types = LeaveType.objects.filter(is_active=True)
    
    if request.user.is_hr_admin:
        employees = Employee.objects.filter(employment_status='active').select_related('user')
    elif request.user.is_manager and current_employee:
        employees = Employee.objects.filter(reporting_manager=request.user).select_related('user')
    else:
        employees = []
    
    context = {
        'page_obj': page_obj,
        'leave_applications': page_obj,
        'leave_types': leave_types,
        'employees': employees,
        'status_filter': status_filter,
        'leave_type_filter': leave_type_filter,
        'employee_filter': employee_filter,
        'current_employee': current_employee,
    }
    
    return render(request, 'leave_management/list.html', context)

@login_required
def apply_leave(request):
    """Apply for leave"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        try:
            leave_type = get_object_or_404(LeaveType, id=request.POST.get('leave_type'))
            start_date = datetime.strptime(request.POST.get('start_date'), '%Y-%m-%d').date()
            end_date = datetime.strptime(request.POST.get('end_date'), '%Y-%m-%d').date()
            
            # Validate dates
            if start_date < date.today():
                messages.error(request, 'Start date cannot be in the past.')
                return redirect('leave_management:apply')
            
            if end_date < start_date:
                messages.error(request, 'End date cannot be before start date.')
                return redirect('leave_management:apply')
            
            # Calculate total days
            total_days = (end_date - start_date).days + 1
            
            # Check leave balance
            current_year = date.today().year
            leave_balance = LeaveBalance.objects.filter(
                employee=employee,
                leave_type=leave_type,
                year=current_year
            ).first()
            
            if leave_balance and leave_balance.available_days < total_days:
                messages.error(request, f'Insufficient leave balance. Available: {leave_balance.available_days} days')
                return redirect('leave_management:apply')
            
            # Create leave application
            leave_application = LeaveApplication.objects.create(
                employee=employee,
                leave_type=leave_type,
                start_date=start_date,
                end_date=end_date,
                total_days=total_days,
                reason=request.POST.get('reason'),
                contact_details=request.POST.get('contact_details', ''),
                reporting_manager=employee.reporting_manager,
                applied_date=timezone.now(),
                status='pending_approval'
            )
            
            # Update leave balance (pending days)
            if leave_balance:
                leave_balance.pending_days += total_days
                leave_balance.calculate_available_days()
            
            messages.success(request, f'Leave application {leave_application.application_id} submitted successfully!')
            return redirect('leave_management:list')
            
        except Exception as e:
            messages.error(request, f'Error submitting leave application: {str(e)}')
    
    # Get leave types and balances
    leave_types = LeaveType.objects.filter(is_active=True)
    current_year = date.today().year
    leave_balances = LeaveBalance.objects.filter(
        employee=employee,
        year=current_year
    ).select_related('leave_type')
    
    context = {
        'employee': employee,
        'leave_types': leave_types,
        'leave_balances': leave_balances,
    }
    
    return render(request, 'leave_management/apply.html', context)

@login_required
def leave_balance(request):
    """View leave balances"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    current_year = date.today().year
    leave_balances = LeaveBalance.objects.filter(
        employee=employee,
        year=current_year
    ).select_related('leave_type')
    
    # Get leave history
    leave_history = LeaveApplication.objects.filter(
        employee=employee,
        status='approved'
    ).select_related('leave_type').order_by('-start_date')[:10]
    
    context = {
        'employee': employee,
        'leave_balances': leave_balances,
        'leave_history': leave_history,
        'current_year': current_year,
    }
    
    return render(request, 'leave_management/balance.html', context)

@login_required
def pending_approvals(request):
    """View pending leave approvals for managers"""
    if not (request.user.is_hr_admin or request.user.is_manager):
        messages.error(request, 'You do not have permission to view pending approvals.')
        return redirect('leave_management:list')
    
    # Get pending leave applications for team members
    if request.user.is_hr_admin:
        # HR can see all pending approvals
        pending_leaves = LeaveApplication.objects.filter(status='pending_approval')
    else:
        # Managers can see their team's pending approvals
        team_employees = Employee.objects.filter(reporting_manager=request.user)
        pending_leaves = LeaveApplication.objects.filter(
            employee__in=team_employees,
            status='pending_approval'
        )
    
    pending_leaves = pending_leaves.select_related('employee__user', 'leave_type').order_by('-created_at')
    
    # Add today's date and urgent threshold for urgency calculation
    from datetime import date, timedelta
    today = date.today()
    urgent_threshold = today + timedelta(days=3)  # 3 days from today
    
    # Count urgent leaves
    urgent_count = 0
    for leave in pending_leaves:
        if leave.start_date <= urgent_threshold:
            urgent_count += 1
    
    context = {
        'pending_leaves': pending_leaves,
        'today': today,
        'urgent_threshold': urgent_threshold,
        'urgent_count': urgent_count,
    }
    
    return render(request, 'leave_management/pending_approvals.html', context)

@login_required
def approve_leave(request, pk):
    """Approve or reject leave application"""
    leave_application = get_object_or_404(LeaveApplication, pk=pk)
    
    # Check permissions
    if not (request.user.is_hr_admin or 
            (request.user.is_manager and leave_application.reporting_manager == request.user)):
        messages.error(request, 'You do not have permission to approve this leave.')
        return redirect('leave_management:list')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        comments = request.POST.get('comments', '')
        
        if action == 'approve':
            leave_application.status = 'approved'
            leave_application.manager_approval_status = 'approved'
            leave_application.manager_approval_date = timezone.now()
            leave_application.manager_comments = comments
            leave_application.final_approver = request.user
            leave_application.final_approval_date = timezone.now()
            
            # Update leave balance
            leave_balance = LeaveBalance.objects.filter(
                employee=leave_application.employee,
                leave_type=leave_application.leave_type,
                year=leave_application.start_date.year
            ).first()
            
            if leave_balance:
                leave_balance.used_days += leave_application.total_days
                leave_balance.pending_days -= leave_application.total_days
                leave_balance.calculate_available_days()
            
            messages.success(request, f'Leave application {leave_application.application_id} approved successfully!')
            
        elif action == 'reject':
            leave_application.status = 'rejected'
            leave_application.manager_approval_status = 'rejected'
            leave_application.manager_approval_date = timezone.now()
            leave_application.manager_comments = comments
            
            # Restore leave balance
            leave_balance = LeaveBalance.objects.filter(
                employee=leave_application.employee,
                leave_type=leave_application.leave_type,
                year=leave_application.start_date.year
            ).first()
            
            if leave_balance:
                leave_balance.pending_days -= leave_application.total_days
                leave_balance.calculate_available_days()
            
            messages.success(request, f'Leave application {leave_application.application_id} rejected.')
        
        leave_application.save()
        return redirect('leave_management:pending_approvals')
    
    context = {
        'leave_application': leave_application,
    }
    
    return render(request, 'leave_management/approve.html', context)
