#!/usr/bin/env python3
"""
Create Employee profiles for main user accounts and add attendance data
"""
import os
import django
from datetime import date, datetime, timedelta
import random

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hrms.settings')
django.setup()

from accounts.models import User
from employees.models import Employee
from core.models import Department, Designation, Location
from attendance.models import WorkSchedule, AttendanceRecord
from django.utils import timezone

def create_employee_profiles():
    """Create Employee profiles for main user accounts"""
    
    # Get required objects
    hr_dept = Department.objects.get(name="Human Resources")
    it_dept = Department.objects.get(name="Information Technology")
    sales_dept = Department.objects.get(name="Sales")
    finance_dept = Department.objects.get(name="Finance")
    
    hr_director = Designation.objects.get(title="HR Director")
    hr_manager = Designation.objects.get(title="HR Manager")
    hr_executive = Designation.objects.get(title="HR Executive")
    it_manager = Designation.objects.get(title="IT Manager")
    sales_manager = Designation.objects.get(title="Sales Manager")
    developer = Designation.objects.get(title="Developer")
    
    head_office = Location.objects.get(name="Head Office")
    work_schedule = WorkSchedule.objects.filter(name="Standard 9-6").first()
    
    # Employee profiles to create
    employee_data = [
        {
            'username': 'admin',
            'employee_id': 'EMP001',
            'designation': hr_director,
            'department': hr_dept,
            'current_salary': 150000.00,
            'reporting_manager': None
        },
        {
            'username': 'hr_admin',
            'employee_id': 'EMP002',
            'designation': hr_manager,
            'department': hr_dept,
            'current_salary': 120000.00,
            'reporting_manager': 'admin'
        },
        {
            'username': 'hr_manager',
            'employee_id': 'EMP003',
            'designation': hr_manager,
            'department': hr_dept,
            'current_salary': 110000.00,
            'reporting_manager': 'admin'
        },
        {
            'username': 'team_lead_it',
            'employee_id': 'EMP004',
            'designation': it_manager,
            'department': it_dept,
            'current_salary': 130000.00,
            'reporting_manager': 'admin'
        },
        {
            'username': 'team_lead_sales',
            'employee_id': 'EMP005',
            'designation': sales_manager,
            'department': sales_dept,
            'current_salary': 125000.00,
            'reporting_manager': 'admin'
        },
        {
            'username': 'employee1',
            'employee_id': 'EMP006',
            'designation': hr_executive,
            'department': hr_dept,
            'current_salary': 75000.00,
            'reporting_manager': 'hr_admin'
        }
    ]
    
    created_employees = []
    
    for emp_data in employee_data:
        try:
            user = User.objects.get(username=emp_data['username'])
            
            # Check if employee profile already exists
            if hasattr(user, 'employee_profile'):
                print(f"✅ Employee profile already exists for {user.username}")
                created_employees.append(user.employee_profile)
                continue
            
            # Get reporting manager
            reporting_manager = None
            if emp_data['reporting_manager']:
                reporting_manager = User.objects.get(username=emp_data['reporting_manager'])
            
            # Create employee profile
            employee = Employee.objects.create(
                user=user,
                employee_id=emp_data['employee_id'],
                date_of_joining=date.today() - timedelta(days=random.randint(30, 365)),
                employment_type='permanent',
                employment_status='active',
                designation=emp_data['designation'],
                department=emp_data['department'],
                location=head_office,
                reporting_manager=reporting_manager,
                current_salary=emp_data['current_salary'],
                work_schedule=work_schedule
            )
            
            created_employees.append(employee)
            print(f"✅ Created employee profile: {employee.employee_id} - {user.get_full_name()}")
            
        except User.DoesNotExist:
            print(f"❌ User {emp_data['username']} not found")
        except Exception as e:
            print(f"❌ Error creating employee for {emp_data['username']}: {e}")
    
    return created_employees

def create_attendance_data(employees):
    """Create attendance data for the last 30 days"""
    
    print("\n=== Creating Attendance Data ===")
    
    # Create attendance for last 30 days
    start_date = date.today() - timedelta(days=30)
    end_date = date.today()
    
    for employee in employees:
        print(f"Creating attendance for {employee.employee_id}...")
        
        current_date = start_date
        while current_date <= end_date:
            # Skip weekends for most employees
            if current_date.weekday() < 5:  # Monday = 0, Friday = 4
                
                # 90% chance of being present
                if random.random() < 0.9:
                    status = 'present'
                    
                    # Random check-in time (8:30 AM to 9:30 AM)
                    check_in_hour = random.randint(8, 9)
                    check_in_minute = random.randint(0, 59) if check_in_hour == 8 else random.randint(0, 30)
                    check_in_time = datetime.combine(current_date, datetime.min.time().replace(
                        hour=check_in_hour, minute=check_in_minute
                    ))
                    check_in_time = timezone.make_aware(check_in_time)
                    
                    # Random check-out time (5:30 PM to 7:00 PM)
                    check_out_hour = random.randint(17, 18)
                    check_out_minute = random.randint(30, 59) if check_out_hour == 17 else random.randint(0, 59)
                    check_out_time = datetime.combine(current_date, datetime.min.time().replace(
                        hour=check_out_hour, minute=check_out_minute
                    ))
                    check_out_time = timezone.make_aware(check_out_time)
                    
                    # Calculate work hours
                    work_duration = check_out_time - check_in_time
                    total_minutes = work_duration.total_seconds() / 60
                    break_minutes = 60  # 1 hour break
                    work_minutes = total_minutes - break_minutes
                    total_work_hours = max(0, work_minutes / 60)
                    
                    # Calculate overtime (if more than 8 hours)
                    overtime_hours = max(0, total_work_hours - 8)
                    
                else:
                    # 10% chance of being absent or on leave
                    status = random.choice(['absent', 'on_leave'])
                    check_in_time = None
                    check_out_time = None
                    total_work_hours = 0
                    overtime_hours = 0
                
                # Create or update attendance record
                attendance, created = AttendanceRecord.objects.get_or_create(
                    employee=employee,
                    date=current_date,
                    defaults={
                        'check_in_time': check_in_time,
                        'check_out_time': check_out_time,
                        'status': status,
                        'total_work_hours': total_work_hours,
                        'overtime_hours': overtime_hours,
                        'check_in_location': 'Office',
                        'check_out_location': 'Office',
                    }
                )
                
                if created:
                    print(f"  ✅ {current_date}: {status}")
            
            current_date += timedelta(days=1)

def main():
    print("🚀 Creating Employee Profiles and Attendance Data...")
    print("=" * 60)
    
    # Create employee profiles
    employees = create_employee_profiles()
    
    if employees:
        # Create attendance data
        create_attendance_data(employees)
        
        print("\n" + "=" * 60)
        print("✅ SUCCESS! Employee profiles and attendance data created.")
        print(f"📊 Created profiles for {len(employees)} employees")
        print("🎯 All attendance functionality should now work properly!")
        
        print("\n🔐 Test with these accounts:")
        print("• admin / admin123 (Super Admin)")
        print("• hr_admin / hrpass123 (HR Admin)")
        print("• employee1 / employee123 (Employee)")
        
    else:
        print("❌ No employee profiles were created.")

if __name__ == "__main__":
    main()
