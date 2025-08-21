from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import date, timedelta

from core.models import Location, Department, Designation, Holiday, CompanyPolicy
from employees.models import Employee
from attendance.models import WorkSchedule
from leave_management.models import LeaveType, LeaveBalance
from payroll.models import SalaryStructure, SalaryComponent

User = get_user_model()

class Command(BaseCommand):
    help = 'Setup initial data for HRMS system'

    def add_arguments(self, parser):
        parser.add_argument(
            '--create-superuser',
            action='store_true',
            help='Create a superuser account',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Setting up initial HRMS data...'))

        # Create Locations
        self.create_locations()
        
        # Create Departments
        self.create_departments()
        
        # Create Designations
        self.create_designations()
        
        # Create Work Schedules
        self.create_work_schedules()
        
        # Create Leave Types
        self.create_leave_types()
        
        # Create Salary Components
        self.create_salary_components()
        
        # Create Salary Structures
        self.create_salary_structures()
        
        # Create Holidays
        self.create_holidays()
        
        # Create Company Policies
        self.create_company_policies()
        
        # Create superuser if requested
        if options['create_superuser']:
            self.create_superuser()

        self.stdout.write(self.style.SUCCESS('Initial data setup completed successfully!'))

    def create_locations(self):
        self.stdout.write('Creating locations...')
        
        locations_data = [
            {
                'name': 'Head Office',
                'code': 'HO',
                'address': '123 Business District, Downtown',
                'city': 'New York',
                'state': 'NY',
                'country': 'USA',
                'postal_code': '10001',
                'phone_number': '+1-555-0100',
                'email': 'headoffice@company.com',
                'timezone': 'America/New_York'
            },
            {
                'name': 'West Coast Office',
                'code': 'WC',
                'address': '456 Tech Valley, Silicon Valley',
                'city': 'San Francisco',
                'state': 'CA',
                'country': 'USA',
                'postal_code': '94105',
                'phone_number': '+1-555-0200',
                'email': 'westcoast@company.com',
                'timezone': 'America/Los_Angeles'
            },
            {
                'name': 'International Office',
                'code': 'IO',
                'address': '789 Global Plaza, Business District',
                'city': 'London',
                'state': 'England',
                'country': 'UK',
                'postal_code': 'SW1A 1AA',
                'phone_number': '+44-20-7946-0958',
                'email': 'international@company.com',
                'timezone': 'Europe/London'
            }
        ]
        
        for location_data in locations_data:
            location, created = Location.objects.get_or_create(
                code=location_data['code'],
                defaults=location_data
            )
            if created:
                self.stdout.write(f'  Created location: {location.name}')

    def create_departments(self):
        self.stdout.write('Creating departments...')
        
        head_office = Location.objects.get(code='HO')
        
        departments_data = [
            {'name': 'Human Resources', 'code': 'HR', 'description': 'Human Resources Department'},
            {'name': 'Information Technology', 'code': 'IT', 'description': 'IT Department'},
            {'name': 'Finance', 'code': 'FIN', 'description': 'Finance Department'},
            {'name': 'Marketing', 'code': 'MKT', 'description': 'Marketing Department'},
            {'name': 'Sales', 'code': 'SAL', 'description': 'Sales Department'},
            {'name': 'Operations', 'code': 'OPS', 'description': 'Operations Department'},
            {'name': 'Research & Development', 'code': 'RND', 'description': 'R&D Department'},
        ]
        
        for dept_data in departments_data:
            dept_data['location'] = head_office
            department, created = Department.objects.get_or_create(
                code=dept_data['code'],
                defaults=dept_data
            )
            if created:
                self.stdout.write(f'  Created department: {department.name}')

    def create_designations(self):
        self.stdout.write('Creating designations...')
        
        departments = {
            'HR': Department.objects.get(code='HR'),
            'IT': Department.objects.get(code='IT'),
            'FIN': Department.objects.get(code='FIN'),
            'MKT': Department.objects.get(code='MKT'),
            'SAL': Department.objects.get(code='SAL'),
            'OPS': Department.objects.get(code='OPS'),
            'RND': Department.objects.get(code='RND'),
        }
        
        designations_data = [
            # HR Designations
            {'title': 'HR Director', 'code': 'HRDIR', 'department': 'HR', 'level': 1},
            {'title': 'HR Manager', 'code': 'HRMGR', 'department': 'HR', 'level': 2},
            {'title': 'HR Executive', 'code': 'HREXE', 'department': 'HR', 'level': 3},
            {'title': 'HR Assistant', 'code': 'HRAST', 'department': 'HR', 'level': 4},
            
            # IT Designations
            {'title': 'CTO', 'code': 'CTO', 'department': 'IT', 'level': 1},
            {'title': 'IT Manager', 'code': 'ITMGR', 'department': 'IT', 'level': 2},
            {'title': 'Senior Developer', 'code': 'SRDEV', 'department': 'IT', 'level': 3},
            {'title': 'Developer', 'code': 'DEV', 'department': 'IT', 'level': 4},
            {'title': 'Junior Developer', 'code': 'JRDEV', 'department': 'IT', 'level': 5},
            
            # Finance Designations
            {'title': 'CFO', 'code': 'CFO', 'department': 'FIN', 'level': 1},
            {'title': 'Finance Manager', 'code': 'FINMGR', 'department': 'FIN', 'level': 2},
            {'title': 'Accountant', 'code': 'ACC', 'department': 'FIN', 'level': 3},
            
            # Marketing Designations
            {'title': 'Marketing Director', 'code': 'MKTDIR', 'department': 'MKT', 'level': 1},
            {'title': 'Marketing Manager', 'code': 'MKTMGR', 'department': 'MKT', 'level': 2},
            {'title': 'Marketing Executive', 'code': 'MKTEXE', 'department': 'MKT', 'level': 3},
            
            # Sales Designations
            {'title': 'Sales Director', 'code': 'SALDIR', 'department': 'SAL', 'level': 1},
            {'title': 'Sales Manager', 'code': 'SALMGR', 'department': 'SAL', 'level': 2},
            {'title': 'Sales Executive', 'code': 'SALEXE', 'department': 'SAL', 'level': 3},
        ]
        
        for desig_data in designations_data:
            dept_code = desig_data.pop('department')
            desig_data['department'] = departments[dept_code]
            
            designation, created = Designation.objects.get_or_create(
                code=desig_data['code'],
                defaults=desig_data
            )
            if created:
                self.stdout.write(f'  Created designation: {designation.title}')

    def create_work_schedules(self):
        self.stdout.write('Creating work schedules...')
        
        locations = Location.objects.all()
        
        schedules_data = [
            {
                'name': 'Standard 9-6',
                'description': 'Standard 9 AM to 6 PM schedule',
                'start_time': '09:00',
                'end_time': '18:00',
                'break_duration_minutes': 60,
                'monday': True, 'tuesday': True, 'wednesday': True, 'thursday': True, 'friday': True,
                'saturday': False, 'sunday': False,
                'grace_period_minutes': 15,
                'overtime_threshold_minutes': 480
            },
            {
                'name': 'Flexible Hours',
                'description': 'Flexible working hours with core hours',
                'start_time': '09:00',
                'end_time': '18:00',
                'break_duration_minutes': 60,
                'flexible_hours': True,
                'core_hours_start': '10:00',
                'core_hours_end': '16:00',
                'monday': True, 'tuesday': True, 'wednesday': True, 'thursday': True, 'friday': True,
                'saturday': False, 'sunday': False,
                'grace_period_minutes': 30,
                'overtime_threshold_minutes': 480
            },
            {
                'name': 'Night Shift',
                'description': 'Night shift 10 PM to 7 AM',
                'start_time': '22:00',
                'end_time': '07:00',
                'break_duration_minutes': 60,
                'monday': True, 'tuesday': True, 'wednesday': True, 'thursday': True, 'friday': True,
                'saturday': False, 'sunday': False,
                'grace_period_minutes': 15,
                'overtime_threshold_minutes': 480
            }
        ]
        
        for location in locations:
            for schedule_data in schedules_data:
                schedule_data['location'] = location
                schedule, created = WorkSchedule.objects.get_or_create(
                    name=schedule_data['name'],
                    location=location,
                    defaults=schedule_data
                )
                if created:
                    self.stdout.write(f'  Created work schedule: {schedule.name} for {location.name}')

    def create_leave_types(self):
        self.stdout.write('Creating leave types...')
        
        leave_types_data = [
            {
                'name': 'Annual Leave',
                'code': 'AL',
                'description': 'Annual vacation leave',
                'max_days_per_year': 21,
                'max_consecutive_days': 15,
                'accrual_type': 'monthly',
                'accrual_rate': 1.75,
                'is_carry_forward_allowed': True,
                'max_carry_forward_days': 5,
                'is_encashment_allowed': True,
                'min_notice_days': 3,
                'requires_approval': True
            },
            {
                'name': 'Sick Leave',
                'code': 'SL',
                'description': 'Medical/sick leave',
                'max_days_per_year': 12,
                'max_consecutive_days': 7,
                'accrual_type': 'monthly',
                'accrual_rate': 1.0,
                'is_carry_forward_allowed': False,
                'requires_medical_certificate': True,
                'medical_certificate_days': 3,
                'min_notice_days': 0,
                'requires_approval': True
            },
            {
                'name': 'Casual Leave',
                'code': 'CL',
                'description': 'Casual/personal leave',
                'max_days_per_year': 12,
                'max_consecutive_days': 3,
                'accrual_type': 'monthly',
                'accrual_rate': 1.0,
                'is_carry_forward_allowed': False,
                'min_notice_days': 1,
                'requires_approval': True
            },
            {
                'name': 'Maternity Leave',
                'code': 'ML',
                'description': 'Maternity leave for female employees',
                'max_days_per_year': 180,
                'max_consecutive_days': 180,
                'accrual_type': 'none',
                'is_gender_specific': True,
                'applicable_gender': 'F',
                'min_notice_days': 30,
                'requires_approval': True
            },
            {
                'name': 'Paternity Leave',
                'code': 'PL',
                'description': 'Paternity leave for male employees',
                'max_days_per_year': 15,
                'max_consecutive_days': 15,
                'accrual_type': 'none',
                'is_gender_specific': True,
                'applicable_gender': 'M',
                'min_notice_days': 15,
                'requires_approval': True
            },
            {
                'name': 'Compensatory Off',
                'code': 'CO',
                'description': 'Compensatory off for overtime work',
                'max_days_per_year': 24,
                'max_consecutive_days': 2,
                'accrual_type': 'none',
                'is_carry_forward_allowed': False,
                'min_notice_days': 1,
                'requires_approval': True
            }
        ]
        
        for leave_data in leave_types_data:
            leave_type, created = LeaveType.objects.get_or_create(
                code=leave_data['code'],
                defaults=leave_data
            )
            if created:
                self.stdout.write(f'  Created leave type: {leave_type.name}')

    def create_salary_components(self):
        self.stdout.write('Creating salary components...')
        
        components_data = [
            # Earnings
            {'name': 'Basic Salary', 'code': 'BASIC', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'display_order': 1},
            {'name': 'House Rent Allowance', 'code': 'HRA', 'component_type': 'earning', 'calculation_type': 'percentage', 'percentage': 40.0, 'is_taxable': True, 'display_order': 2},
            {'name': 'Transport Allowance', 'code': 'TA', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'display_order': 3},
            {'name': 'Medical Allowance', 'code': 'MA', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'display_order': 4},
            {'name': 'Special Allowance', 'code': 'SA', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'display_order': 5},
            {'name': 'Performance Bonus', 'code': 'PB', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'is_variable': True, 'display_order': 6},
            {'name': 'Overtime Pay', 'code': 'OT', 'component_type': 'earning', 'calculation_type': 'fixed', 'is_taxable': True, 'is_variable': True, 'display_order': 7},
            
            # Deductions
            {'name': 'Provident Fund', 'code': 'PF', 'component_type': 'deduction', 'calculation_type': 'percentage', 'percentage': 12.0, 'is_statutory': True, 'display_order': 1},
            {'name': 'Employee State Insurance', 'code': 'ESI', 'component_type': 'deduction', 'calculation_type': 'percentage', 'percentage': 0.75, 'is_statutory': True, 'display_order': 2},
            {'name': 'Professional Tax', 'code': 'PT', 'component_type': 'deduction', 'calculation_type': 'fixed', 'is_statutory': True, 'display_order': 3},
            {'name': 'Income Tax', 'code': 'IT', 'component_type': 'deduction', 'calculation_type': 'fixed', 'is_statutory': True, 'is_variable': True, 'display_order': 4},
            {'name': 'Loan Deduction', 'code': 'LOAN', 'component_type': 'deduction', 'calculation_type': 'fixed', 'is_variable': True, 'display_order': 5},
            {'name': 'Other Deductions', 'code': 'OTHER_DED', 'component_type': 'deduction', 'calculation_type': 'fixed', 'is_variable': True, 'display_order': 6},
        ]
        
        for comp_data in components_data:
            component, created = SalaryComponent.objects.get_or_create(
                code=comp_data['code'],
                defaults=comp_data
            )
            if created:
                self.stdout.write(f'  Created salary component: {component.name}')

    def create_salary_structures(self):
        self.stdout.write('Creating salary structures...')
        
        locations = Location.objects.all()
        
        structures_data = [
            {
                'name': 'Entry Level',
                'description': 'Salary structure for entry level employees',
                'min_salary': 30000,
                'max_salary': 50000,
                'effective_from': date.today()
            },
            {
                'name': 'Mid Level',
                'description': 'Salary structure for mid level employees',
                'min_salary': 50000,
                'max_salary': 100000,
                'effective_from': date.today()
            },
            {
                'name': 'Senior Level',
                'description': 'Salary structure for senior level employees',
                'min_salary': 100000,
                'max_salary': 200000,
                'effective_from': date.today()
            },
            {
                'name': 'Management Level',
                'description': 'Salary structure for management level employees',
                'min_salary': 200000,
                'max_salary': 500000,
                'effective_from': date.today()
            }
        ]
        
        for location in locations:
            for struct_data in structures_data:
                struct_data['location'] = location
                structure, created = SalaryStructure.objects.get_or_create(
                    name=struct_data['name'],
                    location=location,
                    defaults=struct_data
                )
                if created:
                    self.stdout.write(f'  Created salary structure: {structure.name} for {location.name}')

    def create_holidays(self):
        self.stdout.write('Creating holidays...')
        
        current_year = date.today().year
        locations = Location.objects.all()
        
        holidays_data = [
            {'name': 'New Year\'s Day', 'date': date(current_year, 1, 1)},
            {'name': 'Independence Day', 'date': date(current_year, 7, 4)},
            {'name': 'Labor Day', 'date': date(current_year, 9, 1)},
            {'name': 'Thanksgiving', 'date': date(current_year, 11, 28)},
            {'name': 'Christmas Day', 'date': date(current_year, 12, 25)},
        ]
        
        for location in locations:
            for holiday_data in holidays_data:
                holiday_data['location'] = location
                holiday, created = Holiday.objects.get_or_create(
                    name=holiday_data['name'],
                    date=holiday_data['date'],
                    location=location,
                    defaults=holiday_data
                )
                if created:
                    self.stdout.write(f'  Created holiday: {holiday.name} for {location.name}')

    def create_company_policies(self):
        self.stdout.write('Creating company policies...')
        
        policies_data = [
            {
                'name': 'Standard Leave Policy',
                'policy_type': 'leave',
                'description': 'Standard leave policy for all employees',
                'content': {
                    'annual_leave_days': 21,
                    'sick_leave_days': 12,
                    'casual_leave_days': 12,
                    'carry_forward_limit': 5,
                    'encashment_allowed': True
                },
                'effective_from': date.today()
            },
            {
                'name': 'Standard Attendance Policy',
                'policy_type': 'attendance',
                'description': 'Standard attendance policy for all employees',
                'content': {
                    'working_hours_per_day': 8,
                    'working_days_per_week': 5,
                    'grace_period_minutes': 15,
                    'half_day_threshold_hours': 4,
                    'overtime_rate_multiplier': 1.5
                },
                'effective_from': date.today()
            },
            {
                'name': 'Standard Payroll Policy',
                'policy_type': 'payroll',
                'description': 'Standard payroll policy for all employees',
                'content': {
                    'pay_frequency': 'monthly',
                    'pay_date': 1,
                    'pf_contribution_rate': 12.0,
                    'esi_contribution_rate': 0.75,
                    'professional_tax': 200
                },
                'effective_from': date.today()
            }
        ]
        
        locations = Location.objects.all()
        
        for location in locations:
            for policy_data in policies_data:
                policy_data['location'] = location
                policy, created = CompanyPolicy.objects.get_or_create(
                    name=policy_data['name'],
                    location=location,
                    defaults=policy_data
                )
                if created:
                    self.stdout.write(f'  Created policy: {policy.name} for {location.name}')

    def create_superuser(self):
        self.stdout.write('Creating superuser...')
        
        if User.objects.filter(username='admin').exists():
            self.stdout.write('  Superuser already exists')
            return
        
        # Create superuser
        user = User.objects.create_user(
            username='admin',
            email='admin@company.com',
            password='admin123',
            first_name='System',
            last_name='Administrator',
            role='super_admin',
            is_staff=True,
            is_superuser=True,
            employee_id='EMP001',
            location=Location.objects.first(),
            department=Department.objects.get(code='HR')
        )
        
        self.stdout.write(f'  Created superuser: {user.username}')
        self.stdout.write(f'  Login credentials: admin / admin123')

    def create_sample_employees(self):
        """Create sample employees for testing"""
        self.stdout.write('Creating sample employees...')
        
        # This method can be extended to create sample employee data
        pass
