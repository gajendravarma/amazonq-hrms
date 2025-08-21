from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, timedelta, datetime, time
import random
from decimal import Decimal

from core.models import Location, Department, Designation, HRMSNotification
from employees.models import Employee, EmployeeDocument, EmployeeEducation, EmployeeExperience, EmployeeSkill
from attendance.models import WorkSchedule, AttendanceRecord, AttendanceDevice
from leave_management.models import LeaveType, LeaveBalance, LeaveApplication
from payroll.models import SalaryStructure, EmployeeSalary, PayrollPeriod, PayrollRecord, SalarySlip
from recruitment.models import JobRequisition, JobPosting, Candidate, JobApplication

User = get_user_model()

class Command(BaseCommand):
    help = 'Create dummy data for HRMS system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--employees',
            type=int,
            default=20,
            help='Number of employees to create',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating dummy data for HRMS...'))
        
        num_employees = options['employees']
        
        # Create privilege level users
        self.create_privilege_users()
        
        # Create dummy employees
        self.create_dummy_employees(num_employees)
        
        # Create attendance data
        self.create_attendance_data()
        
        # Create leave data
        self.create_leave_data()
        
        # Create payroll data
        self.create_payroll_data()
        
        # Create recruitment data
        self.create_recruitment_data()
        
        # Create notifications
        self.create_notifications()
        
        self.stdout.write(self.style.SUCCESS('Dummy data creation completed!'))

    def create_privilege_users(self):
        self.stdout.write('Creating privilege level users...')
        
        locations = Location.objects.all()
        departments = Department.objects.all()
        
        users_data = [
            {
                'username': 'hr_admin',
                'email': 'hr.admin@company.com',
                'password': 'hrpass123',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'role': 'hr_admin',
                'employee_id': 'EMP002',
                'department': departments.get(code='HR'),
                'location': locations.first(),
            },
            {
                'username': 'hr_manager',
                'email': 'hr.manager@company.com',
                'password': 'hrmanager123',
                'first_name': 'Michael',
                'last_name': 'Brown',
                'role': 'hr_manager',
                'employee_id': 'EMP003',
                'department': departments.get(code='HR'),
                'location': locations.first(),
            },
            {
                'username': 'team_lead_it',
                'email': 'teamlead.it@company.com',
                'password': 'teamlead123',
                'first_name': 'David',
                'last_name': 'Wilson',
                'role': 'team_lead',
                'employee_id': 'EMP004',
                'department': departments.get(code='IT'),
                'location': locations.first(),
            },
            {
                'username': 'team_lead_sales',
                'email': 'teamlead.sales@company.com',
                'password': 'teamlead123',
                'first_name': 'Jennifer',
                'last_name': 'Davis',
                'role': 'team_lead',
                'employee_id': 'EMP005',
                'department': departments.get(code='SAL'),
                'location': locations.first(),
            },
            {
                'username': 'employee1',
                'email': 'john.doe@company.com',
                'password': 'employee123',
                'first_name': 'John',
                'last_name': 'Doe',
                'role': 'employee',
                'employee_id': 'EMP006',
                'department': departments.get(code='IT'),
                'location': locations.first(),
            }
        ]
        
        for user_data in users_data:
            if not User.objects.filter(username=user_data['username']).exists():
                user = User.objects.create_user(**user_data)
                self.stdout.write(f'  Created user: {user.username} (Password: {user_data["password"]})')

    def create_dummy_employees(self, num_employees):
        self.stdout.write(f'Creating {num_employees} dummy employees...')
        
        locations = list(Location.objects.all())
        departments = list(Department.objects.all())
        designations = list(Designation.objects.all())
        
        first_names = ['John', 'Jane', 'Michael', 'Sarah', 'David', 'Lisa', 'Robert', 'Emily', 'James', 'Jessica',
                      'William', 'Ashley', 'Richard', 'Amanda', 'Joseph', 'Stephanie', 'Thomas', 'Melissa', 'Christopher', 'Nicole']
        last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                     'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
        
        for i in range(num_employees):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            username = f"{first_name.lower()}.{last_name.lower()}{i+10}"
            email = f"{username}@company.com"
            employee_id = f"EMP{str(i+10).zfill(3)}"
            
            # Skip if user already exists
            if User.objects.filter(username=username).exists():
                continue
            
            location = random.choice(locations)
            department = random.choice(departments)
            
            # Get designations for this department, fallback to any designation
            dept_designations = [d for d in designations if d.department == department]
            if not dept_designations:
                designation = random.choice(designations)
            else:
                designation = random.choice(dept_designations)
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                password='employee123',
                first_name=first_name,
                last_name=last_name,
                role='employee',
                employee_id=employee_id,
                location=location,
                department=department,
                phone_number=f"+1-555-{random.randint(1000, 9999)}"
            )
            
            # Create employee profile
            employee = Employee.objects.create(
                user=user,
                employee_id=employee_id,
                date_of_joining=date.today() - timedelta(days=random.randint(30, 1095)),
                employment_type=random.choice(['permanent', 'contract', 'intern']),
                employment_status='active',
                designation=designation,
                department=department,
                location=location,
                current_salary=Decimal(str(random.randint(30000, 150000))),
                work_schedule=WorkSchedule.objects.filter(location=location).first()
            )
            
            # Create employee education
            EmployeeEducation.objects.create(
                employee=employee,
                level=random.choice(['bachelor', 'master', 'diploma']),
                institution=f"{random.choice(['State', 'Tech', 'Business', 'Engineering'])} University",
                degree=random.choice(['Computer Science', 'Business Administration', 'Engineering', 'Marketing']),
                field_of_study=random.choice(['Technology', 'Business', 'Engineering', 'Arts']),
                start_year=random.randint(2015, 2020),
                end_year=random.randint(2018, 2023),
                grade_percentage=Decimal(str(random.randint(60, 95)))
            )
            
            # Create employee skills
            skills = ['Python', 'JavaScript', 'SQL', 'Project Management', 'Communication', 'Leadership', 'Marketing', 'Sales']
            for skill in random.sample(skills, random.randint(2, 4)):
                EmployeeSkill.objects.create(
                    employee=employee,
                    skill_name=skill,
                    proficiency_level=random.choice(['beginner', 'intermediate', 'advanced']),
                    years_of_experience=random.randint(1, 5)
                )
            
            self.stdout.write(f'  Created employee: {employee.employee_id} - {user.get_full_name()}')

    def create_attendance_data(self):
        self.stdout.write('Creating attendance data...')
        
        employees = Employee.objects.filter(employment_status='active')
        
        # Create attendance devices
        for location in Location.objects.all():
            AttendanceDevice.objects.get_or_create(
                name=f"Biometric Device - {location.name}",
                device_type='biometric',
                device_id=f"BIO_{location.code}_001",
                location=location
            )
        
        # Create attendance records for last 30 days
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        for employee in employees[:15]:  # Create for first 15 employees
            current_date = start_date
            while current_date <= end_date:
                # Skip weekends
                if current_date.weekday() < 5:  # Monday=0, Friday=4
                    status = random.choices(
                        ['present', 'absent', 'half_day', 'on_leave'],
                        weights=[80, 5, 10, 5]
                    )[0]
                    
                    check_in_time = None
                    check_out_time = None
                    total_work_hours = 0
                    
                    if status == 'present':
                        # Random check-in time between 8:30 and 9:30
                        check_in_hour = random.randint(8, 9)
                        check_in_minute = random.randint(0, 59)
                        check_in_time = datetime.combine(current_date, time(check_in_hour, check_in_minute))
                        
                        # Check-out time 8-9 hours later
                        work_hours = random.uniform(7.5, 9.5)
                        check_out_time = check_in_time + timedelta(hours=work_hours)
                        total_work_hours = work_hours
                    
                    elif status == 'half_day':
                        check_in_hour = random.randint(8, 9)
                        check_in_minute = random.randint(0, 59)
                        check_in_time = datetime.combine(current_date, time(check_in_hour, check_in_minute))
                        check_out_time = check_in_time + timedelta(hours=4)
                        total_work_hours = 4
                    
                    AttendanceRecord.objects.create(
                        employee=employee,
                        date=current_date,
                        check_in_time=check_in_time,
                        check_out_time=check_out_time,
                        total_work_hours=Decimal(str(total_work_hours)),
                        status=status,
                        check_in_location=employee.location.name if check_in_time else '',
                        check_out_location=employee.location.name if check_out_time else ''
                    )
                
                current_date += timedelta(days=1)
        
        self.stdout.write('  Created attendance records for last 30 days')

    def create_leave_data(self):
        self.stdout.write('Creating leave data...')
        
        employees = Employee.objects.filter(employment_status='active')
        leave_types = LeaveType.objects.all()
        current_year = date.today().year
        
        # Create leave balances
        for employee in employees:
            for leave_type in leave_types:
                LeaveBalance.objects.get_or_create(
                    employee=employee,
                    leave_type=leave_type,
                    year=current_year,
                    defaults={
                        'allocated_days': leave_type.max_days_per_year,
                        'used_days': random.randint(0, min(5, leave_type.max_days_per_year)),
                        'available_days': leave_type.max_days_per_year - random.randint(0, min(5, leave_type.max_days_per_year))
                    }
                )
        
        # Create leave applications
        for employee in employees[:10]:  # Create for first 10 employees
            for _ in range(random.randint(1, 3)):
                leave_type = random.choice(leave_types)
                start_date = date.today() + timedelta(days=random.randint(1, 60))
                days = random.randint(1, min(5, leave_type.max_consecutive_days))
                end_date = start_date + timedelta(days=days-1)
                
                LeaveApplication.objects.create(
                    employee=employee,
                    leave_type=leave_type,
                    start_date=start_date,
                    end_date=end_date,
                    total_days=days,
                    reason=f"Personal work - {random.choice(['family function', 'medical appointment', 'personal matter'])}",
                    status=random.choice(['pending_approval', 'approved', 'rejected']),
                    reporting_manager=User.objects.filter(role__in=['team_lead', 'hr_manager']).first()
                )
        
        self.stdout.write('  Created leave balances and applications')

    def create_payroll_data(self):
        self.stdout.write('Creating payroll data...')
        
        employees = Employee.objects.filter(employment_status='active')
        locations = Location.objects.all()
        
        # Create payroll periods
        current_date = date.today()
        for i in range(3):  # Last 3 months
            period_start = date(current_date.year, current_date.month - i, 1)
            if period_start.month == 12:
                period_end = date(period_start.year, 12, 31)
            else:
                period_end = date(period_start.year, period_start.month + 1, 1) - timedelta(days=1)
            
            pay_date = period_end + timedelta(days=1)
            
            for location in locations:
                period, created = PayrollPeriod.objects.get_or_create(
                    name=f"{period_start.strftime('%B %Y')} - {location.name}",
                    start_date=period_start,
                    end_date=period_end,
                    pay_date=pay_date,
                    location=location,
                    defaults={
                        'status': 'completed' if i > 0 else 'in_progress',
                        'total_employees': employees.filter(location=location).count()
                    }
                )
        
        # Create employee salaries
        salary_structures = SalaryStructure.objects.all()
        for employee in employees:
            structure = salary_structures.filter(location=employee.location).first()
            if structure:
                basic_salary = employee.current_salary or random.randint(30000, 100000)
                EmployeeSalary.objects.get_or_create(
                    employee=employee,
                    salary_structure=structure,
                    defaults={
                        'basic_salary': basic_salary,
                        'gross_salary': basic_salary * Decimal('1.4'),
                        'ctc': basic_salary * Decimal('1.6'),
                        'effective_from': employee.date_of_joining,
                        'is_active': True
                    }
                )
        
        # Create payroll records for completed periods
        completed_periods = PayrollPeriod.objects.filter(status='completed')
        for period in completed_periods[:2]:  # Last 2 completed periods
            for employee in employees.filter(location=period.location)[:10]:
                salary = employee.salary_assignments.filter(is_active=True).first()
                if salary:
                    PayrollRecord.objects.get_or_create(
                        payroll_period=period,
                        employee=employee,
                        defaults={
                            'basic_salary': salary.basic_salary,
                            'gross_salary': salary.gross_salary,
                            'total_earnings': salary.gross_salary,
                            'total_deductions': salary.gross_salary * Decimal('0.2'),
                            'net_salary': salary.gross_salary * Decimal('0.8'),
                            'working_days': 22,
                            'present_days': random.randint(20, 22),
                            'status': 'paid'
                        }
                    )
        
        # Create salary slips
        payroll_records = PayrollRecord.objects.filter(status='paid')
        for record in payroll_records:
            SalarySlip.objects.get_or_create(
                payroll_record=record,
                defaults={
                    'is_generated': True,
                    'generated_date': timezone.now(),
                    'is_emailed': True,
                    'email_sent_date': timezone.now(),
                    'email_sent_to': record.employee.user.email
                }
            )
        
        self.stdout.write('  Created payroll periods, employee salaries, and salary slips')

    def create_recruitment_data(self):
        self.stdout.write('Creating recruitment data...')
        
        departments = Department.objects.all()
        locations = Location.objects.all()
        designations = Designation.objects.all()
        
        # Create job requisitions
        for i in range(5):
            department = random.choice(departments)
            designation = random.choice(designations.filter(department=department))
            
            requisition = JobRequisition.objects.create(
                title=f"{designation.title} - {department.name}",
                department=department,
                location=random.choice(locations),
                designation=designation,
                employment_type=random.choice(['permanent', 'contract']),
                number_of_positions=random.randint(1, 3),
                job_description=f"We are looking for a skilled {designation.title} to join our {department.name} team.",
                required_skills=f"Required skills for {designation.title} position",
                min_experience_years=random.randint(0, 3),
                max_experience_years=random.randint(3, 8),
                min_salary=random.randint(30000, 60000),
                max_salary=random.randint(60000, 120000),
                status=random.choice(['approved', 'pending']),
                priority=random.choice(['medium', 'high']),
                requested_by=User.objects.filter(role__in=['hr_admin', 'hr_manager']).first()
            )
            
            # Create job posting
            if requisition.status == 'approved':
                JobPosting.objects.create(
                    job_requisition=requisition,
                    title=requisition.title,
                    description=requisition.job_description,
                    requirements=requisition.required_skills,
                    status='active',
                    posting_date=timezone.now(),
                    expiry_date=timezone.now() + timedelta(days=30)
                )
        
        # Create candidates
        candidate_names = [
            ('Alice', 'Cooper'), ('Bob', 'Smith'), ('Carol', 'Johnson'), ('Daniel', 'Brown'),
            ('Eva', 'Davis'), ('Frank', 'Wilson'), ('Grace', 'Miller'), ('Henry', 'Moore'),
            ('Ivy', 'Taylor'), ('Jack', 'Anderson')
        ]
        
        for first_name, last_name in candidate_names:
            Candidate.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=f"{first_name.lower()}.{last_name.lower()}@email.com",
                phone_number=f"+1-555-{random.randint(1000, 9999)}",
                current_designation=random.choice(['Developer', 'Analyst', 'Manager', 'Executive']),
                current_company=random.choice(['Tech Corp', 'Business Inc', 'Solutions Ltd']),
                total_experience_years=random.randint(1, 8),
                current_salary=random.randint(40000, 100000),
                expected_salary=random.randint(50000, 120000),
                notice_period_days=random.choice([15, 30, 60]),
                source=random.choice(['company_website', 'linkedin', 'referral']),
                skills=f"Skills relevant to {random.choice(['development', 'analysis', 'management'])}"
            )
        
        # Create job applications
        job_postings = JobPosting.objects.filter(status='active')
        candidates = Candidate.objects.all()
        
        for posting in job_postings:
            # Random number of applications per posting
            num_applications = random.randint(2, 5)
            selected_candidates = random.sample(list(candidates), min(num_applications, len(candidates)))
            
            for candidate in selected_candidates:
                JobApplication.objects.create(
                    job_posting=posting,
                    candidate=candidate,
                    status=random.choice(['applied', 'screening', 'shortlisted', 'interviewed']),
                    screening_score=random.randint(60, 95),
                    overall_rating=random.randint(3, 5)
                )
        
        self.stdout.write('  Created job requisitions, postings, candidates, and applications')

    def create_notifications(self):
        self.stdout.write('Creating notifications...')
        
        users = User.objects.all()
        hr_users = User.objects.filter(role__in=['hr_admin', 'hr_manager'])
        
        notification_data = [
            {
                'title': 'Welcome to HRMS',
                'message': 'Welcome to the Human Resource Management System. Please update your profile.',
                'notification_type': 'info'
            },
            {
                'title': 'Leave Application Approved',
                'message': 'Your leave application for next week has been approved.',
                'notification_type': 'success'
            },
            {
                'title': 'Attendance Regularization Required',
                'message': 'Please regularize your attendance for yesterday.',
                'notification_type': 'warning'
            },
            {
                'title': 'Salary Slip Generated',
                'message': 'Your salary slip for this month has been generated and emailed.',
                'notification_type': 'info'
            },
            {
                'title': 'Profile Update Required',
                'message': 'Please update your emergency contact information.',
                'notification_type': 'warning'
            }
        ]
        
        for user in users:
            # Create 2-3 notifications per user
            for _ in range(random.randint(2, 3)):
                notif_data = random.choice(notification_data)
                HRMSNotification.objects.create(
                    title=notif_data['title'],
                    message=notif_data['message'],
                    notification_type=notif_data['notification_type'],
                    recipient=user,
                    sender=random.choice(hr_users) if hr_users else None,
                    is_read=random.choice([True, False])
                )
        
        self.stdout.write('  Created notifications for all users')

    def get_user_credentials(self):
        """Display all user credentials"""
        self.stdout.write(self.style.SUCCESS('\n=== USER CREDENTIALS ==='))
        
        users_info = [
            ('Super Admin', 'admin', 'admin123', 'Full system access'),
            ('HR Admin', 'hr_admin', 'hrpass123', 'HR administration'),
            ('HR Manager', 'hr_manager', 'hrmanager123', 'HR management'),
            ('Team Lead (IT)', 'team_lead_it', 'teamlead123', 'IT team management'),
            ('Team Lead (Sales)', 'team_lead_sales', 'teamlead123', 'Sales team management'),
            ('Employee', 'employee1', 'employee123', 'Regular employee access'),
        ]
        
        for role, username, password, description in users_info:
            self.stdout.write(f'{role:20} | {username:15} | {password:12} | {description}')
        
        self.stdout.write('\nAll other employees have password: employee123')
        self.stdout.write('========================\n')
