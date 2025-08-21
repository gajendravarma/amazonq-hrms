from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, date, timedelta
from .models import AttendanceRecord, WorkSchedule, AttendanceRegularization, OvertimeRequest
from employees.models import Employee

@login_required
def attendance_list(request):
    """List attendance records"""
    # Get current user's employee profile
    try:
        current_employee = request.user.employee_profile
    except:
        current_employee = None
    
    # Base queryset
    if request.user.is_hr_admin:
        # HR can see all attendance
        attendance_records = AttendanceRecord.objects.all()
    elif request.user.is_manager and current_employee:
        # Managers can see their team's attendance
        team_employees = Employee.objects.filter(reporting_manager=request.user)
        attendance_records = AttendanceRecord.objects.filter(employee__in=team_employees)
    elif current_employee:
        # Employees can see only their own attendance
        attendance_records = AttendanceRecord.objects.filter(employee=current_employee)
    else:
        attendance_records = AttendanceRecord.objects.none()
    
    attendance_records = attendance_records.select_related('employee__user', 'employee__department')
    
    # Date filtering
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if not date_from:
        date_from = (date.today() - timedelta(days=30)).strftime('%Y-%m-%d')
    if not date_to:
        date_to = date.today().strftime('%Y-%m-%d')
    
    attendance_records = attendance_records.filter(
        date__range=[date_from, date_to]
    )
    
    # Employee filtering (for HR and managers)
    employee_filter = request.GET.get('employee')
    if employee_filter and (request.user.is_hr_admin or request.user.is_manager):
        attendance_records = attendance_records.filter(employee_id=employee_filter)
    
    # Status filtering
    status_filter = request.GET.get('status')
    if status_filter:
        attendance_records = attendance_records.filter(status=status_filter)
    
    # Order by date (newest first)
    attendance_records = attendance_records.order_by('-date', '-created_at')
    
    # Pagination
    paginator = Paginator(attendance_records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    if request.user.is_hr_admin:
        employees = Employee.objects.filter(employment_status='active').select_related('user')
    elif request.user.is_manager and current_employee:
        employees = Employee.objects.filter(reporting_manager=request.user).select_related('user')
    else:
        employees = []
    
    # Calculate summary stats
    total_records = attendance_records.count()
    present_count = attendance_records.filter(status='present').count()
    absent_count = attendance_records.filter(status='absent').count()
    leave_count = attendance_records.filter(status='on_leave').count()
    
    context = {
        'page_obj': page_obj,
        'attendance_records': page_obj,
        'employees': employees,
        'date_from': date_from,
        'date_to': date_to,
        'employee_filter': employee_filter,
        'status_filter': status_filter,
        'total_records': total_records,
        'present_count': present_count,
        'absent_count': absent_count,
        'leave_count': leave_count,
        'current_employee': current_employee,
    }
    
    return render(request, 'attendance/list.html', context)

@login_required
def mark_attendance(request):
    """Mark attendance for current user with location tracking"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    today = date.today()
    
    # Check if attendance already marked today
    existing_attendance = AttendanceRecord.objects.filter(
        employee=employee,
        date=today
    ).first()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        # Get location data from POST
        latitude = request.POST.get('latitude')
        longitude = request.POST.get('longitude')
        address = request.POST.get('address', 'Unknown Location')
        
        # Format location string
        location_str = address
        if latitude and longitude:
            location_str = f"{address} (Lat: {latitude}, Lng: {longitude})"
        
        if action == 'check_in':
            if existing_attendance:
                if existing_attendance.check_in_time:
                    messages.warning(request, 'You have already checked in today!')
                else:
                    # Update existing record with check-in
                    existing_attendance.check_in_time = timezone.now()
                    existing_attendance.status = 'present'
                    existing_attendance.check_in_location = location_str
                    existing_attendance.check_in_ip = request.META.get('REMOTE_ADDR')
                    existing_attendance.save()
                    messages.success(request, f'Check-in recorded successfully at {existing_attendance.check_in_time.strftime("%H:%M")}!')
            else:
                # Create new attendance record
                AttendanceRecord.objects.create(
                    employee=employee,
                    date=today,
                    check_in_time=timezone.now(),
                    status='present',
                    check_in_location=location_str,
                    check_in_ip=request.META.get('REMOTE_ADDR')
                )
                messages.success(request, f'Check-in recorded successfully at {timezone.now().strftime("%H:%M")}!')
            
        elif action == 'check_out' and existing_attendance:
            if existing_attendance.check_out_time:
                messages.warning(request, 'You have already checked out today!')
            elif not existing_attendance.check_in_time:
                messages.error(request, 'Please check in first before checking out!')
            else:
                # Update existing record with check-out
                existing_attendance.check_out_time = timezone.now()
                existing_attendance.check_out_location = location_str
                existing_attendance.check_out_ip = request.META.get('REMOTE_ADDR')
                existing_attendance.calculate_work_hours()
                messages.success(request, f'Check-out recorded successfully at {existing_attendance.check_out_time.strftime("%H:%M")}! Total work hours: {existing_attendance.total_work_hours}h')
            
        elif action == 'break_start' and existing_attendance:
            if not existing_attendance.check_in_time:
                messages.error(request, 'Please check in first before taking a break!')
            elif existing_attendance.break_start_time and not existing_attendance.break_end_time:
                messages.warning(request, 'Break is already active!')
            else:
                existing_attendance.break_start_time = timezone.now()
                existing_attendance.save()
                messages.success(request, f'Break started at {existing_attendance.break_start_time.strftime("%H:%M")}!')
            
        elif action == 'break_end' and existing_attendance:
            if not existing_attendance.break_start_time:
                messages.error(request, 'No active break to end!')
            elif existing_attendance.break_end_time:
                messages.warning(request, 'Break has already been ended!')
            else:
                existing_attendance.break_end_time = timezone.now()
                # Calculate break duration
                break_duration = existing_attendance.break_end_time - existing_attendance.break_start_time
                break_minutes = int(break_duration.total_seconds() / 60)
                existing_attendance.total_break_minutes += break_minutes
                existing_attendance.save()
                messages.success(request, f'Break ended at {existing_attendance.break_end_time.strftime("%H:%M")}! Break duration: {break_minutes} minutes')
        
        return redirect('attendance:mark')
    
    # Get today's attendance record
    today_attendance = AttendanceRecord.objects.filter(
        employee=employee,
        date=today
    ).first()
    
    # Get recent attendance records
    recent_attendance = AttendanceRecord.objects.filter(
        employee=employee
    ).order_by('-date')[:7]
    
    context = {
        'employee': employee,
        'today_attendance': today_attendance,
        'recent_attendance': recent_attendance,
        'today': today,
    }
    
    return render(request, 'attendance/mark.html', context)

@login_required
def regularize_attendance(request):
    """Request attendance regularization"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        try:
            attendance_date = request.POST.get('attendance_date')
            attendance_record = get_object_or_404(
                AttendanceRecord,
                employee=employee,
                date=attendance_date
            )
            
            # Check if regularization already requested
            existing_request = AttendanceRegularization.objects.filter(
                employee=employee,
                attendance_record=attendance_record,
                status='pending'
            ).first()
            
            if existing_request:
                messages.warning(request, 'Regularization request already submitted for this date.')
            else:
                # Create regularization request
                regularization = AttendanceRegularization.objects.create(
                    employee=employee,
                    attendance_record=attendance_record,
                    request_type=request.POST.get('request_type'),
                    reason=request.POST.get('reason'),
                    requested_check_in=request.POST.get('requested_check_in') or None,
                    requested_check_out=request.POST.get('requested_check_out') or None,
                )
                
                messages.success(request, 'Regularization request submitted successfully!')
                return redirect('attendance:regularize')
                
        except Exception as e:
            messages.error(request, f'Error submitting request: {str(e)}')
    
    # Get attendance records that can be regularized (last 7 days)
    end_date = date.today()
    start_date = end_date - timedelta(days=7)
    
    attendance_records = AttendanceRecord.objects.filter(
        employee=employee,
        date__range=[start_date, end_date]
    ).order_by('-date')
    
    # Get pending regularization requests
    pending_requests = AttendanceRegularization.objects.filter(
        employee=employee,
        status='pending'
    ).select_related('attendance_record').order_by('-created_at')
    
    context = {
        'employee': employee,
        'attendance_records': attendance_records,
        'pending_requests': pending_requests,
    }
    
    return render(request, 'attendance/regularize.html', context)

@login_required
def attendance_report(request):
    """Generate attendance reports"""
    if not request.user.is_hr_admin and not request.user.is_manager:
        messages.error(request, 'You do not have permission to view reports.')
        return redirect('attendance:list')
    
    # Date range
    date_from = request.GET.get('date_from', (date.today() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to = request.GET.get('date_to', date.today().strftime('%Y-%m-%d'))
    
    # Base queryset
    if request.user.is_hr_admin:
        employees = Employee.objects.filter(employment_status='active')
    else:
        employees = Employee.objects.filter(reporting_manager=request.user, employment_status='active')
    
    # Generate report data
    report_data = []
    for employee in employees:
        attendance_records = AttendanceRecord.objects.filter(
            employee=employee,
            date__range=[date_from, date_to]
        )
        
        total_days = attendance_records.count()
        present_days = attendance_records.filter(status='present').count()
        absent_days = attendance_records.filter(status='absent').count()
        leave_days = attendance_records.filter(status='on_leave').count()
        half_days = attendance_records.filter(status='half_day').count()
        
        avg_work_hours = attendance_records.filter(
            status='present',
            total_work_hours__gt=0
        ).aggregate(avg_hours=Avg('total_work_hours'))['avg_hours'] or 0
        
        attendance_percentage = (present_days / total_days * 100) if total_days > 0 else 0
        
        report_data.append({
            'employee': employee,
            'total_days': total_days,
            'present_days': present_days,
            'absent_days': absent_days,
            'leave_days': leave_days,
            'half_days': half_days,
            'avg_work_hours': round(avg_work_hours, 2),
            'attendance_percentage': round(attendance_percentage, 1),
        })
    
    context = {
        'report_data': report_data,
        'date_from': date_from,
        'date_to': date_to,
    }
    
    return render(request, 'attendance/report.html', context)

@login_required
def overtime_request(request):
    """Request overtime approval"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        try:
            OvertimeRequest.objects.create(
                employee=employee,
                date=request.POST.get('date'),
                planned_start_time=request.POST.get('planned_start_time'),
                planned_end_time=request.POST.get('planned_end_time'),
                planned_hours=request.POST.get('planned_hours'),
                reason=request.POST.get('reason'),
            )
            
            messages.success(request, 'Overtime request submitted successfully!')
            return redirect('attendance:overtime_request')
            
        except Exception as e:
            messages.error(request, f'Error submitting request: {str(e)}')
    
    # Get pending and recent overtime requests
    overtime_requests = OvertimeRequest.objects.filter(
        employee=employee
    ).order_by('-created_at')[:10]
    
    # Add date context for form validation
    today = date.today()
    max_date = today + timedelta(days=30)  # Allow requests up to 30 days in advance
    
    context = {
        'employee': employee,
        'overtime_requests': overtime_requests,
        'today': today,
        'max_date': max_date,
    }
    
    return render(request, 'attendance/overtime_request.html', context)

@login_required
def regularization_request(request):
    """Handle attendance regularization requests"""
    try:
        employee = request.user.employee_profile
    except:
        messages.error(request, 'Employee profile not found.')
        return redirect('dashboard:home')
    
    if request.method == 'POST':
        try:
            attendance_id = request.POST.get('attendance_id')
            attendance_record = get_object_or_404(
                AttendanceRecord,
                id=attendance_id,
                employee=employee
            )
            
            # Check if regularization already requested
            existing_request = AttendanceRegularization.objects.filter(
                employee=employee,
                attendance_record=attendance_record,
                status='pending'
            ).first()
            
            if existing_request:
                messages.warning(request, 'Regularization request already submitted for this date.')
            else:
                # Create regularization request
                regularization = AttendanceRegularization.objects.create(
                    employee=employee,
                    attendance_record=attendance_record,
                    request_type=request.POST.get('reason', 'other'),
                    reason=request.POST.get('explanation'),
                    requested_check_in=request.POST.get('actual_check_in') or None,
                    requested_check_out=request.POST.get('actual_check_out') or None,
                )
                
                messages.success(request, 'Regularization request submitted successfully!')
                
        except Exception as e:
            messages.error(request, f'Error submitting request: {str(e)}')
    
    return redirect('attendance:mark')

@login_required
def location_tracking(request):
    """View employee locations for HR/Managers"""
    if not request.user.is_hr_admin and not request.user.is_manager:
        messages.error(request, 'You do not have permission to view location tracking.')
        return redirect('attendance:list')
    
    today = date.today()
    
    # Get today's attendance records with location data
    if request.user.is_hr_admin:
        attendance_records = AttendanceRecord.objects.filter(
            date=today,
            status='present'
        ).select_related('employee__user', 'employee__department')
    else:
        # Managers can see their team's locations
        team_employees = Employee.objects.filter(reporting_manager=request.user)
        attendance_records = AttendanceRecord.objects.filter(
            date=today,
            status='present',
            employee__in=team_employees
        ).select_related('employee__user', 'employee__department')
    
    # Categorize locations
    office_count = 0
    remote_count = 0
    unknown_count = 0
    
    for record in attendance_records:
        location = record.check_in_location or ''
        if 'office' in location.lower():
            office_count += 1
        elif location and location != 'Unknown Location':
            remote_count += 1
        else:
            unknown_count += 1
    
    context = {
        'attendance_records': attendance_records,
        'office_count': office_count,
        'remote_count': remote_count,
        'unknown_count': unknown_count,
        'today': today,
    }
    
    return render(request, 'attendance/location_tracking.html', context)
