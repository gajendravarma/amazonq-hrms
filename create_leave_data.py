#!/usr/bin/env python3
"""
Create sample leave applications for testing
"""
import os
import django
from datetime import date, timedelta
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hrms.settings')
django.setup()

from accounts.models import User
from employees.models import Employee
from leave_management.models import LeaveType, LeaveApplication, LeaveBalance
from django.utils import timezone

def create_leave_data():
    """Create sample leave applications"""
    
    print("🍃 Creating Leave Management Sample Data...")
    print("=" * 50)
    
    # Use existing leave types
    leave_types = list(LeaveType.objects.all())
    
    if not leave_types:
        print("❌ No leave types found. Creating basic leave types...")
        # Create basic leave types if none exist
        leave_types_data = [
            {'name': 'Annual Leave', 'code': 'AL', 'max_days_per_year': 21},
            {'name': 'Sick Leave', 'code': 'SL', 'max_days_per_year': 10},
        ]
        
        for lt_data in leave_types_data:
            leave_type = LeaveType.objects.create(
                name=lt_data['name'],
                code=lt_data['code'],
                max_days_per_year=lt_data['max_days_per_year'],
                is_active=True
            )
            leave_types.append(leave_type)
            print(f"✅ Created leave type: {leave_type.name}")
    else:
        print(f"✅ Found {len(leave_types)} existing leave types")
    
    # Get employees
    employees = Employee.objects.all()[:6]  # Get first 6 employees
    
    if not employees:
        print("❌ No employees found. Please create employee profiles first.")
        return
    
    print(f"✅ Found {len(employees)} employees")
    
    # Create leave balances for employees
    for employee in employees:
        for leave_type in leave_types:
            used_days = random.randint(0, min(5, leave_type.max_days_per_year))
            balance, created = LeaveBalance.objects.get_or_create(
                employee=employee,
                leave_type=leave_type,
                year=2025,
                defaults={
                    'allocated_days': leave_type.max_days_per_year,
                    'used_days': used_days,
                    'available_days': leave_type.max_days_per_year - used_days
                }
            )
            if created:
                print(f"✅ Created leave balance for {employee.employee_id} - {leave_type.name}")
    
    # Create sample leave applications
    today = date.today()
    
    leave_applications_data = [
        {
            'employee_index': 0,
            'leave_type_name': 'Annual Leave',
            'start_date': today + timedelta(days=2),
            'end_date': today + timedelta(days=4),
            'reason': 'Family vacation planned for the weekend',
            'status': 'pending_approval'
        },
        {
            'employee_index': 1,
            'leave_type_name': 'Sick Leave',
            'start_date': today + timedelta(days=1),
            'end_date': today + timedelta(days=1),
            'reason': 'Doctor appointment for regular checkup',
            'status': 'pending_approval'
        },
        {
            'employee_index': 2,
            'leave_type_name': 'Casual Leave',
            'start_date': today + timedelta(days=5),
            'end_date': today + timedelta(days=7),
            'reason': 'Personal matters to attend to',
            'status': 'pending_approval'
        },
        {
            'employee_index': 3,
            'leave_type_name': 'Annual Leave',
            'start_date': today + timedelta(days=10),
            'end_date': today + timedelta(days=15),
            'reason': 'Annual vacation with family',
            'status': 'approved'
        },
        {
            'employee_index': 4,
            'leave_type_name': 'Sick Leave',
            'start_date': today + timedelta(days=1),
            'end_date': today + timedelta(days=2),
            'reason': 'Medical treatment required',
            'status': 'pending_approval'
        },
        {
            'employee_index': 5,
            'leave_type_name': 'Compensatory Off',
            'start_date': today + timedelta(days=3),
            'end_date': today + timedelta(days=3),
            'reason': 'Comp off for weekend work',
            'status': 'pending_approval'
        },
    ]
    
    for app_data in leave_applications_data:
        if app_data['employee_index'] < len(employees):
            employee = employees[app_data['employee_index']]
            
            # Find leave type by name
            leave_type = None
            for lt in leave_types:
                if lt.name == app_data['leave_type_name']:
                    leave_type = lt
                    break
            
            if not leave_type:
                continue
            
            # Calculate days
            start_date = app_data['start_date']
            end_date = app_data['end_date']
            total_days = (end_date - start_date).days + 1
            
            # Get reporting manager
            reporting_manager = employee.reporting_manager
            if not reporting_manager:
                # Use hr_admin as default approver
                reporting_manager = User.objects.filter(username='hr_admin').first()
            
            leave_app, created = LeaveApplication.objects.get_or_create(
                employee=employee,
                leave_type=leave_type,
                start_date=start_date,
                end_date=end_date,
                defaults={
                    'application_id': f'LA{employee.id:03d}{leave_type.id:02d}{start_date.strftime("%m%d")}',
                    'reason': app_data['reason'],
                    'total_days': total_days,
                    'status': app_data['status'],
                    'reporting_manager': reporting_manager,
                    'applied_date': timezone.now()
                }
            )
            
            if created:
                print(f"✅ Created leave application: {employee.employee_id} - {leave_type.name} ({start_date} to {end_date})")
    
    print("\n" + "=" * 50)
    print("✅ Leave management sample data created successfully!")
    
    # Print summary
    pending_count = LeaveApplication.objects.filter(status='pending_approval').count()
    approved_count = LeaveApplication.objects.filter(status='approved').count()
    
    print(f"📊 Summary:")
    print(f"   • Leave Types: {LeaveType.objects.count()}")
    print(f"   • Leave Balances: {LeaveBalance.objects.count()}")
    print(f"   • Pending Applications: {pending_count}")
    print(f"   • Approved Applications: {approved_count}")
    print(f"   • Total Applications: {LeaveApplication.objects.count()}")

if __name__ == "__main__":
    create_leave_data()
