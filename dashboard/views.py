from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Count, Q, Sum
from django.utils import timezone
from datetime import datetime, timedelta
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from accounts.models import User
from employees.models import Employee
from attendance.models import AttendanceRecord
from leave_management.models import LeaveApplication, LeaveBalance
from payroll.models import PayrollRecord
from recruitment.models import JobApplication, JobRequisition
from core.models import Location, Department, HRMSNotification

def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name()}!')
            return redirect('dashboard:home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'dashboard/login.html')

def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('dashboard:login')

@login_required
def home(request):
    """Main dashboard home page"""
    user = request.user
    context = {
        'user': user,
        'current_date': timezone.now().date(),
    }
    
    # Role-based dashboard data
    if user.role == 'super_admin':
        context.update(get_super_admin_dashboard_data(user))
    elif user.role in ['hr_admin', 'hr_manager']:
        context.update(get_hr_dashboard_data(user))
    elif user.role == 'team_lead':
        context.update(get_manager_dashboard_data(user))
    else:
        context.update(get_employee_dashboard_data(user))
    
    return render(request, 'dashboard/home.html', context)

def get_super_admin_dashboard_data(user):
    """Get dashboard data for super admin"""
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    # Employee statistics
    total_employees = Employee.objects.filter(employment_status='active').count()
    new_hires_this_month = Employee.objects.filter(
        date_of_joining__gte=current_month,
        employment_status='active'
    ).count()
    
    # Location-wise employee distribution
    location_stats = Employee.objects.filter(employment_status='active').values(
        'location__name'
    ).annotate(count=Count('id')).order_by('-count')
    
    # Department-wise employee distribution
    department_stats = Employee.objects.filter(employment_status='active').values(
        'department__name'
    ).annotate(count=Count('id')).order_by('-count')
    
    # Attendance statistics
    today_attendance = AttendanceRecord.objects.filter(date=today).aggregate(
        present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent')),
        on_leave=Count('id', filter=Q(status='on_leave'))
    )
    
    # Leave statistics
    pending_leaves = LeaveApplication.objects.filter(
        status='pending_approval'
    ).count()
    
    leaves_this_month = LeaveApplication.objects.filter(
        start_date__gte=current_month,
        status='approved'
    ).count()
    
    # Recruitment statistics
    active_job_openings = JobRequisition.objects.filter(
        status='approved'
    ).count()
    
    pending_applications = JobApplication.objects.filter(
        status__in=['applied', 'screening', 'shortlisted']
    ).count()
    
    # Recent activities
    recent_notifications = HRMSNotification.objects.filter(
        recipient=user
    ).order_by('-created_at')[:10]
    
    return {
        'dashboard_type': 'super_admin',
        'total_employees': total_employees,
        'new_hires_this_month': new_hires_this_month,
        'location_stats': location_stats,
        'department_stats': department_stats,
        'today_attendance': today_attendance,
        'pending_leaves': pending_leaves,
        'leaves_this_month': leaves_this_month,
        'active_job_openings': active_job_openings,
        'pending_applications': pending_applications,
        'recent_notifications': recent_notifications,
    }

def get_hr_dashboard_data(user):
    """Get dashboard data for HR admin/manager"""
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    # Filter by user's location if not super admin
    location_filter = Q()
    if user.location:
        location_filter = Q(location=user.location)
    
    # Employee statistics
    total_employees = Employee.objects.filter(
        employment_status='active'
    ).filter(location_filter).count()
    
    # Pending approvals
    pending_leaves = LeaveApplication.objects.filter(
        status='pending_approval',
        employee__location=user.location if user.location else None
    ).count()
    
    # Attendance overview
    today_attendance = AttendanceRecord.objects.filter(
        date=today,
        employee__location=user.location if user.location else None
    ).aggregate(
        present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent')),
        on_leave=Count('id', filter=Q(status='on_leave'))
    )
    
    # Upcoming birthdays (next 7 days)
    next_week = today + timedelta(days=7)
    upcoming_birthdays = Employee.objects.filter(
        employment_status='active',
        user__profile__date_of_birth__month=today.month,
        user__profile__date_of_birth__day__gte=today.day,
        user__profile__date_of_birth__day__lte=next_week.day
    ).filter(location_filter)[:5]
    
    # Document expiry alerts
    expiring_documents = []  # Implement based on document model
    
    return {
        'dashboard_type': 'hr',
        'total_employees': total_employees,
        'pending_leaves': pending_leaves,
        'today_attendance': today_attendance,
        'upcoming_birthdays': upcoming_birthdays,
        'expiring_documents': expiring_documents,
    }

def get_manager_dashboard_data(user):
    """Get dashboard data for team leads/managers"""
    today = timezone.now().date()
    
    # Team members
    team_members = Employee.objects.filter(
        reporting_manager=user,
        employment_status='active'
    )
    
    team_count = team_members.count()
    
    # Team attendance today
    team_attendance = AttendanceRecord.objects.filter(
        date=today,
        employee__in=team_members
    ).aggregate(
        present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent')),
        on_leave=Count('id', filter=Q(status='on_leave'))
    )
    
    # Pending leave approvals
    pending_leave_approvals = LeaveApplication.objects.filter(
        reporting_manager=user,
        status='pending_approval'
    ).count()
    
    # Team performance metrics (placeholder)
    team_performance = {
        'avg_attendance': 95,  # Calculate based on actual data
        'productivity_score': 88,  # Implement based on your metrics
    }
    
    return {
        'dashboard_type': 'manager',
        'team_count': team_count,
        'team_attendance': team_attendance,
        'pending_leave_approvals': pending_leave_approvals,
        'team_performance': team_performance,
        'team_members': team_members[:10],  # Show first 10
    }

def get_employee_dashboard_data(user):
    """Get dashboard data for regular employees"""
    today = timezone.now().date()
    current_month = today.replace(day=1)
    
    try:
        employee = user.employee_profile
    except:
        employee = None
    
    if not employee:
        return {'dashboard_type': 'employee', 'error': 'Employee profile not found'}
    
    # Attendance summary for current month
    monthly_attendance = AttendanceRecord.objects.filter(
        employee=employee,
        date__gte=current_month
    ).aggregate(
        present_days=Count('id', filter=Q(status='present')),
        absent_days=Count('id', filter=Q(status='absent')),
        leave_days=Count('id', filter=Q(status='on_leave'))
    )
    
    # Leave balances
    current_year = today.year
    leave_balances = LeaveBalance.objects.filter(
        employee=employee,
        year=current_year
    ).select_related('leave_type')
    
    # Recent leave applications
    recent_leaves = LeaveApplication.objects.filter(
        employee=employee
    ).order_by('-created_at')[:5]
    
    # Today's attendance
    today_attendance = AttendanceRecord.objects.filter(
        employee=employee,
        date=today
    ).first()
    
    # Upcoming holidays
    upcoming_holidays = []  # Implement based on holiday model
    
    # Recent salary slip
    latest_payroll = PayrollRecord.objects.filter(
        employee=employee
    ).order_by('-payroll_period__start_date').first()
    
    return {
        'dashboard_type': 'employee',
        'employee': employee,
        'monthly_attendance': monthly_attendance,
        'leave_balances': leave_balances,
        'recent_leaves': recent_leaves,
        'today_attendance': today_attendance,
        'upcoming_holidays': upcoming_holidays,
        'latest_payroll': latest_payroll,
    }

@login_required
@require_http_methods(["GET"])
def attendance_chart_data(request):
    """API endpoint for attendance chart data"""
    days = int(request.GET.get('days', 30))
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days)
    
    # Get attendance data for the period
    attendance_data = AttendanceRecord.objects.filter(
        date__range=[start_date, end_date]
    ).values('date').annotate(
        present=Count('id', filter=Q(status='present')),
        absent=Count('id', filter=Q(status='absent')),
        on_leave=Count('id', filter=Q(status='on_leave'))
    ).order_by('date')
    
    # Format data for chart
    chart_data = {
        'labels': [],
        'present': [],
        'absent': [],
        'on_leave': []
    }
    
    for record in attendance_data:
        chart_data['labels'].append(record['date'].strftime('%Y-%m-%d'))
        chart_data['present'].append(record['present'])
        chart_data['absent'].append(record['absent'])
        chart_data['on_leave'].append(record['on_leave'])
    
    return JsonResponse(chart_data)

@login_required
@require_http_methods(["GET"])
def employee_distribution_data(request):
    """API endpoint for employee distribution data"""
    distribution_type = request.GET.get('type', 'department')
    
    if distribution_type == 'department':
        data = Employee.objects.filter(employment_status='active').values(
            'department__name'
        ).annotate(count=Count('id')).order_by('-count')
        
        chart_data = {
            'labels': [item['department__name'] for item in data],
            'data': [item['count'] for item in data]
        }
    
    elif distribution_type == 'location':
        data = Employee.objects.filter(employment_status='active').values(
            'location__name'
        ).annotate(count=Count('id')).order_by('-count')
        
        chart_data = {
            'labels': [item['location__name'] for item in data],
            'data': [item['count'] for item in data]
        }
    
    else:
        chart_data = {'labels': [], 'data': []}
    
    return JsonResponse(chart_data)

@login_required
def profile(request):
    """User profile page"""
    return render(request, 'dashboard/profile.html', {
        'user': request.user
    })

@login_required
def notifications(request):
    """User notifications page"""
    notifications = HRMSNotification.objects.filter(
        recipient=request.user
    ).order_by('-created_at')
    
    # Mark notifications as read
    unread_notifications = notifications.filter(is_read=False)
    unread_notifications.update(is_read=True, read_at=timezone.now())
    
    return render(request, 'dashboard/notifications.html', {
        'notifications': notifications
    })

@login_required
def quick_stats(request):
    """Quick stats API endpoint"""
    user = request.user
    today = timezone.now().date()
    
    stats = {}
    
    if user.role in ['super_admin', 'hr_admin']:
        stats = {
            'total_employees': Employee.objects.filter(employment_status='active').count(),
            'present_today': AttendanceRecord.objects.filter(
                date=today, status='present'
            ).count(),
            'pending_leaves': LeaveApplication.objects.filter(
                status='pending_approval'
            ).count(),
            'active_recruitments': JobRequisition.objects.filter(
                status='approved'
            ).count(),
        }
    
    elif user.role == 'team_lead':
        team_members = Employee.objects.filter(
            reporting_manager=user,
            employment_status='active'
        )
        
        stats = {
            'team_size': team_members.count(),
            'team_present_today': AttendanceRecord.objects.filter(
                date=today,
                employee__in=team_members,
                status='present'
            ).count(),
            'pending_approvals': LeaveApplication.objects.filter(
                reporting_manager=user,
                status='pending_approval'
            ).count(),
        }
    
    return JsonResponse(stats)
