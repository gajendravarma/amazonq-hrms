from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import TimeStampedModel
from decimal import Decimal

class SalaryStructure(TimeStampedModel):
    """Salary structure templates"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='salary_structures')
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE, related_name='salary_structures', null=True, blank=True)
    designation = models.ForeignKey('core.Designation', on_delete=models.CASCADE, related_name='salary_structures', null=True, blank=True)
    
    # Salary range
    min_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Effective dates
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Salary Structure')
        verbose_name_plural = _('Salary Structures')
        ordering = ['name']
    
    def __str__(self):
        return self.name


class SalaryComponent(TimeStampedModel):
    """Salary components (earnings and deductions)"""
    
    COMPONENT_TYPES = [
        ('earning', 'Earning'),
        ('deduction', 'Deduction'),
    ]
    
    CALCULATION_TYPES = [
        ('fixed', 'Fixed Amount'),
        ('percentage', 'Percentage of Basic'),
        ('percentage_gross', 'Percentage of Gross'),
        ('formula', 'Custom Formula'),
    ]
    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)
    component_type = models.CharField(max_length=10, choices=COMPONENT_TYPES)
    calculation_type = models.CharField(max_length=20, choices=CALCULATION_TYPES)
    
    # For percentage calculations
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # For formula calculations
    formula = models.TextField(blank=True, help_text="Python expression for calculation")
    
    # Component properties
    is_taxable = models.BooleanField(default=True)
    is_statutory = models.BooleanField(default=False)  # PF, ESI, etc.
    is_variable = models.BooleanField(default=False)  # Can vary month to month
    is_arrear_applicable = models.BooleanField(default=True)
    
    # Limits
    min_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Display order
    display_order = models.IntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Salary Component')
        verbose_name_plural = _('Salary Components')
        ordering = ['component_type', 'display_order', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.component_type})"


class SalaryStructureComponent(TimeStampedModel):
    """Components in a salary structure"""
    
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.CASCADE, related_name='components')
    component = models.ForeignKey(SalaryComponent, on_delete=models.CASCADE)
    
    # Override component settings for this structure
    is_mandatory = models.BooleanField(default=True)
    default_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    default_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _('Salary Structure Component')
        verbose_name_plural = _('Salary Structure Components')
        unique_together = ['salary_structure', 'component']
    
    def __str__(self):
        return f"{self.salary_structure.name} - {self.component.name}"


class EmployeeSalary(TimeStampedModel):
    """Employee salary assignments"""
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='salary_assignments')
    salary_structure = models.ForeignKey(SalaryStructure, on_delete=models.CASCADE)
    
    # Basic salary details
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2)
    ctc = models.DecimalField(max_digits=12, decimal_places=2)  # Cost to Company
    
    # Effective dates
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Employee Salary')
        verbose_name_plural = _('Employee Salaries')
        ordering = ['-effective_from']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.basic_salary}"


class EmployeeSalaryComponent(TimeStampedModel):
    """Individual salary components for employees"""
    
    employee_salary = models.ForeignKey(EmployeeSalary, on_delete=models.CASCADE, related_name='components')
    component = models.ForeignKey(SalaryComponent, on_delete=models.CASCADE)
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _('Employee Salary Component')
        verbose_name_plural = _('Employee Salary Components')
        unique_together = ['employee_salary', 'component']
    
    def __str__(self):
        return f"{self.employee_salary.employee.employee_id} - {self.component.name}"


class PayrollPeriod(TimeStampedModel):
    """Payroll processing periods"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('finalized', 'Finalized'),
    ]
    
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    pay_date = models.DateField()
    
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='payroll_periods')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    processed_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    processed_date = models.DateTimeField(null=True, blank=True)
    
    # Payroll statistics
    total_employees = models.IntegerField(default=0)
    total_gross_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_deductions = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_net_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _('Payroll Period')
        verbose_name_plural = _('Payroll Periods')
        ordering = ['-start_date']
        unique_together = ['start_date', 'end_date', 'location']
    
    def __str__(self):
        return f"{self.name} ({self.start_date} to {self.end_date})"


class PayrollRecord(TimeStampedModel):
    """Individual employee payroll records"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('calculated', 'Calculated'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('on_hold', 'On Hold'),
    ]
    
    payroll_period = models.ForeignKey(PayrollPeriod, on_delete=models.CASCADE, related_name='payroll_records')
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='payroll_records')
    
    # Salary details
    basic_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    gross_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_earnings = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Attendance impact
    working_days = models.IntegerField(default=0)
    present_days = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    absent_days = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    leave_days = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    overtime_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Leave impact
    paid_leave_days = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    unpaid_leave_days = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    leave_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Overtime and bonuses
    overtime_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    bonus_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    incentive_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Arrears and adjustments
    arrear_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    adjustment_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Tax calculations
    taxable_income = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_deduction = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Approval workflow
    calculated_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='calculated_payrolls')
    calculated_date = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_payrolls')
    approval_date = models.DateTimeField(null=True, blank=True)
    
    # Payment details
    payment_method = models.CharField(max_length=20, choices=[
        ('bank_transfer', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('cheque', 'Cheque'),
    ], default='bank_transfer')
    payment_reference = models.CharField(max_length=100, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Payroll Record')
        verbose_name_plural = _('Payroll Records')
        unique_together = ['payroll_period', 'employee']
        ordering = ['-payroll_period__start_date', 'employee__employee_id']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.payroll_period.name}"


class PayrollComponent(TimeStampedModel):
    """Individual payroll component calculations"""
    
    payroll_record = models.ForeignKey(PayrollRecord, on_delete=models.CASCADE, related_name='components')
    component = models.ForeignKey(SalaryComponent, on_delete=models.CASCADE)
    
    calculated_amount = models.DecimalField(max_digits=10, decimal_places=2)
    actual_amount = models.DecimalField(max_digits=10, decimal_places=2)  # After adjustments
    
    # Calculation details
    base_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    percentage_used = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    formula_used = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Payroll Component')
        verbose_name_plural = _('Payroll Components')
        unique_together = ['payroll_record', 'component']
    
    def __str__(self):
        return f"{self.payroll_record.employee.employee_id} - {self.component.name}"


class SalarySlip(TimeStampedModel):
    """Generated salary slips"""
    
    payroll_record = models.OneToOneField(PayrollRecord, on_delete=models.CASCADE, related_name='salary_slip')
    slip_number = models.CharField(max_length=50, unique=True)
    
    # PDF generation
    pdf_file = models.FileField(upload_to='salary_slips/', null=True, blank=True)
    is_generated = models.BooleanField(default=False)
    generated_date = models.DateTimeField(null=True, blank=True)
    
    # Email delivery
    is_emailed = models.BooleanField(default=False)
    email_sent_date = models.DateTimeField(null=True, blank=True)
    email_sent_to = models.EmailField(blank=True)
    
    # Employee access
    is_downloaded = models.BooleanField(default=False)
    download_count = models.IntegerField(default=0)
    last_downloaded = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Salary Slip')
        verbose_name_plural = _('Salary Slips')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.slip_number} - {self.payroll_record.employee.employee_id}"
    
    def save(self, *args, **kwargs):
        if not self.slip_number:
            self.slip_number = self.generate_slip_number()
        super().save(*args, **kwargs)
    
    def generate_slip_number(self):
        """Generate unique slip number"""
        period = self.payroll_record.payroll_period
        year_month = period.start_date.strftime('%Y%m')
        employee_id = self.payroll_record.employee.employee_id
        return f"SS{year_month}{employee_id}"


class Bonus(TimeStampedModel):
    """Employee bonuses and incentives"""
    
    BONUS_TYPES = [
        ('performance', 'Performance Bonus'),
        ('festival', 'Festival Bonus'),
        ('annual', 'Annual Bonus'),
        ('retention', 'Retention Bonus'),
        ('referral', 'Referral Bonus'),
        ('project', 'Project Completion Bonus'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('paid', 'Paid'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='bonuses')
    bonus_type = models.CharField(max_length=20, choices=BONUS_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    is_taxable = models.BooleanField(default=True)
    
    # Effective period
    effective_date = models.DateField()
    payroll_period = models.ForeignKey(PayrollPeriod, on_delete=models.SET_NULL, null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Approval
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_comments = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Bonus')
        verbose_name_plural = _('Bonuses')
        ordering = ['-effective_date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.title} - {self.amount}"


class LoanAdvance(TimeStampedModel):
    """Employee loans and advances"""
    
    LOAN_TYPES = [
        ('salary_advance', 'Salary Advance'),
        ('personal_loan', 'Personal Loan'),
        ('emergency_loan', 'Emergency Loan'),
        ('festival_advance', 'Festival Advance'),
        ('medical_advance', 'Medical Advance'),
        ('travel_advance', 'Travel Advance'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('defaulted', 'Defaulted'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='loans_advances')
    loan_type = models.CharField(max_length=20, choices=LOAN_TYPES)
    
    # Loan details
    requested_amount = models.DecimalField(max_digits=10, decimal_places=2)
    approved_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Repayment terms
    repayment_months = models.IntegerField()
    monthly_deduction = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    start_deduction_date = models.DateField(null=True, blank=True)
    
    # Current status
    outstanding_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Approval
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Loan/Advance')
        verbose_name_plural = _('Loans/Advances')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.loan_type} - {self.requested_amount}"


class TaxDeclaration(TimeStampedModel):
    """Employee tax declarations"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='tax_declarations')
    financial_year = models.CharField(max_length=10)  # e.g., "2023-24"
    
    # Tax saving investments
    section_80c_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    section_80d_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hra_exemption = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Other declarations
    other_exemptions = models.JSONField(default=dict)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    submitted_date = models.DateTimeField(null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Tax Declaration')
        verbose_name_plural = _('Tax Declarations')
        unique_together = ['employee', 'financial_year']
        ordering = ['-financial_year']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.financial_year}"
