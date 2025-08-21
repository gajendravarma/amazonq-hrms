from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import datetime, date
from .models import PayrollRecord, SalarySlip, PayrollPeriod, EmployeeSalary
from employees.models import Employee
from core.models import Department, Location

@login_required
def payroll_list(request):
    """List payroll records"""
    if not request.user.is_hr_admin:
        messages.error(request, 'You do not have permission to view payroll records.')
        return redirect('dashboard:home')
    
    payroll_records = PayrollRecord.objects.all().select_related(
        'employee__user', 'payroll_period', 'salary_slip'
    ).order_by('-payroll_period__start_date', 'employee__employee_id')
    
    # Filtering
    period_filter = request.GET.get('period')
    if period_filter:
        payroll_records = payroll_records.filter(payroll_period_id=period_filter)
    
    employee_filter = request.GET.get('employee')
    if employee_filter:
        payroll_records = payroll_records.filter(employee_id=employee_filter)
    
    # Pagination
    paginator = Paginator(payroll_records, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    payroll_periods = PayrollPeriod.objects.all().order_by('-start_date')
    employees = Employee.objects.filter(employment_status='active').select_related('user')
    
    context = {
        'page_obj': page_obj,
        'payroll_records': page_obj,
        'payroll_periods': payroll_periods,
        'employees': employees,
        'period_filter': period_filter,
        'employee_filter': employee_filter,
    }
    
    return render(request, 'payroll/list.html', context)

@login_required
def salary_slips(request):
    """View salary slips"""
    try:
        employee = request.user.employee_profile
    except:
        if request.user.is_hr_admin:
            # HR can view all salary slips
            salary_slips = SalarySlip.objects.all().select_related(
                'payroll_record__employee__user', 'payroll_record__payroll_period'
            ).order_by('-payroll_record__payroll_period__start_date')
        else:
            messages.error(request, 'Employee profile not found.')
            return redirect('dashboard:home')
    else:
        # Employee can view only their own salary slips
        salary_slips = SalarySlip.objects.filter(
            payroll_record__employee=employee
        ).select_related('payroll_record__payroll_period').order_by('-payroll_record__payroll_period__start_date')
    
    # Pagination
    paginator = Paginator(salary_slips, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'salary_slips': page_obj,
    }
    
    return render(request, 'payroll/salary_slips.html', context)

@login_required
def download_salary_slip(request, pk):
    """Download salary slip PDF"""
    salary_slip = get_object_or_404(SalarySlip, pk=pk)
    
    # Check permissions
    if not (request.user.is_hr_admin or 
            (hasattr(request.user, 'employee_profile') and 
             salary_slip.payroll_record.employee == request.user.employee_profile)):
        messages.error(request, 'You do not have permission to download this salary slip.')
        return redirect('payroll:salary_slips')
    
    # Update download tracking
    salary_slip.is_downloaded = True
    salary_slip.download_count += 1
    salary_slip.last_downloaded = timezone.now()
    salary_slip.save()
    
    if salary_slip.pdf_file:
        response = HttpResponse(salary_slip.pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{salary_slip.slip_number}.pdf"'
        return response
    else:
        messages.error(request, 'PDF file not found.')
        return redirect('payroll:salary_slips')

@login_required
def process_payroll(request):
    """Process payroll for a period - Main payroll processing page"""
    if not request.user.is_hr_admin:
        messages.error(request, 'You do not have permission to process payroll.')
        return redirect('payroll:list')
    
    # Get filter parameters
    selected_month = int(request.GET.get('month', date.today().month))
    selected_year = int(request.GET.get('year', date.today().year))
    selected_department = request.GET.get('department', '')
    selected_location = request.GET.get('location', '')
    
    # Generate month and year options
    months = [(i, datetime(2023, i, 1).strftime('%B')) for i in range(1, 13)]
    years = list(range(date.today().year - 2, date.today().year + 2))
    
    # Get departments and locations
    departments = Department.objects.all()
    locations = Location.objects.all()
    
    # Get employees based on filters
    employees = Employee.objects.filter(employment_status='active')
    if selected_department:
        employees = employees.filter(department_id=selected_department)
    if selected_location:
        employees = employees.filter(location_id=selected_location)
    
    # Get or create payroll records for the selected period
    employee_payrolls = []
    for employee in employees:
        # Check if payroll record exists for this period
        payroll_record = PayrollRecord.objects.filter(
            employee=employee,
            payroll_period__month=selected_month,
            payroll_period__year=selected_year
        ).first()
        
        if not payroll_record:
            # Create a mock payroll record for display
            salary_assignment = EmployeeSalary.objects.filter(
                employee=employee,
                is_active=True
            ).first()
            
            if salary_assignment:
                payroll_record = PayrollRecord(
                    employee=employee,
                    basic_salary=salary_assignment.basic_salary,
                    gross_salary=salary_assignment.gross_salary,
                    total_earnings=salary_assignment.gross_salary,
                    total_deductions=salary_assignment.gross_salary * 0.2,
                    net_salary=salary_assignment.gross_salary * 0.8,
                    status='pending'
                )
                # Add calculated fields
                payroll_record.total_allowances = salary_assignment.gross_salary - salary_assignment.basic_salary
                payroll_record.overtime_amount = 0
                payroll_record.tax_deduction = salary_assignment.gross_salary * 0.1
        
        if payroll_record:
            employee_payrolls.append(payroll_record)
    
    # Pagination
    paginator = Paginator(employee_payrolls, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Calculate summary
    total_employees = len(employee_payrolls)
    processed = len([p for p in employee_payrolls if hasattr(p, 'id') and p.status == 'processed'])
    pending = total_employees - processed
    total_amount = sum([p.net_salary for p in employee_payrolls if p.net_salary])
    
    payroll_summary = {
        'total_employees': total_employees,
        'processed': processed,
        'pending': pending,
        'total_amount': total_amount,
    }
    
    # Get month name
    selected_month_name = datetime(selected_year, selected_month, 1).strftime('%B')
    
    context = {
        'employee_payrolls': page_obj,
        'months': months,
        'years': years,
        'departments': departments,
        'locations': locations,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'selected_month_name': selected_month_name,
        'selected_department': int(selected_department) if selected_department else '',
        'selected_location': int(selected_location) if selected_location else '',
        'payroll_summary': payroll_summary,
    }
    
    return render(request, 'payroll/process_payroll.html', context)
