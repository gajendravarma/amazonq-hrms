from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import TimeStampedModel
from datetime import date, timedelta

class LeaveType(TimeStampedModel):
    """Types of leaves available"""
    
    ACCRUAL_TYPES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
        ('none', 'No Accrual'),
    ]
    
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    
    # Leave allocation settings
    max_days_per_year = models.IntegerField(default=0)
    max_consecutive_days = models.IntegerField(default=0)
    accrual_type = models.CharField(max_length=20, choices=ACCRUAL_TYPES, default='yearly')
    accrual_rate = models.DecimalField(max_digits=4, decimal_places=2, default=0)  # days per period
    
    # Leave rules
    is_carry_forward_allowed = models.BooleanField(default=False)
    max_carry_forward_days = models.IntegerField(default=0)
    is_encashment_allowed = models.BooleanField(default=False)
    min_notice_days = models.IntegerField(default=1)
    max_advance_days = models.IntegerField(default=365)
    
    # Gender and eligibility
    is_gender_specific = models.BooleanField(default=False)
    applicable_gender = models.CharField(max_length=1, choices=[('M', 'Male'), ('F', 'Female')], blank=True)
    min_service_months = models.IntegerField(default=0)
    
    # Documentation requirements
    requires_medical_certificate = models.BooleanField(default=False)
    medical_certificate_days = models.IntegerField(default=3)
    requires_approval = models.BooleanField(default=True)
    
    # Location and department specific
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='leave_types', null=True, blank=True)
    departments = models.ManyToManyField('core.Department', blank=True, related_name='leave_types')
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Leave Type')
        verbose_name_plural = _('Leave Types')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class LeaveBalance(TimeStampedModel):
    """Employee leave balances"""
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='leave_balances')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    year = models.IntegerField()
    
    # Balance tracking
    allocated_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    used_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    pending_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)  # Applied but not approved
    carry_forward_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    encashed_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Calculated fields
    available_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    class Meta:
        verbose_name = _('Leave Balance')
        verbose_name_plural = _('Leave Balances')
        unique_together = ['employee', 'leave_type', 'year']
        ordering = ['-year', 'leave_type__name']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.leave_type.name} - {self.year}"
    
    def calculate_available_days(self):
        """Calculate available leave days"""
        self.available_days = self.allocated_days + self.carry_forward_days - self.used_days - self.pending_days - self.encashed_days
        self.save()
        return self.available_days
    
    def can_apply_leave(self, days_requested):
        """Check if employee can apply for requested days"""
        return self.available_days >= days_requested


class LeaveApplication(TimeStampedModel):
    """Leave applications by employees"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('pending_approval', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]
    
    LEAVE_DURATION_CHOICES = [
        ('full_day', 'Full Day'),
        ('half_day_morning', 'Half Day - Morning'),
        ('half_day_afternoon', 'Half Day - Afternoon'),
        ('hourly', 'Hourly'),
    ]
    
    # Basic information
    application_id = models.CharField(max_length=20, unique=True)
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='leave_applications')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    
    # Leave dates and duration
    start_date = models.DateField()
    end_date = models.DateField()
    duration_type = models.CharField(max_length=20, choices=LEAVE_DURATION_CHOICES, default='full_day')
    total_days = models.DecimalField(max_digits=4, decimal_places=2)
    
    # Hourly leave specific
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    total_hours = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    
    # Application details
    reason = models.TextField()
    contact_details = models.TextField(blank=True, help_text="Contact details during leave")
    emergency_contact = models.CharField(max_length=100, blank=True)
    
    # Approval workflow
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    applied_date = models.DateTimeField(null=True, blank=True)
    
    # Manager approval
    reporting_manager = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='leave_approvals_as_manager')
    manager_approval_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='pending')
    manager_approval_date = models.DateTimeField(null=True, blank=True)
    manager_comments = models.TextField(blank=True)
    
    # HR approval (if required)
    hr_approval_required = models.BooleanField(default=False)
    hr_approver = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='leave_approvals_as_hr')
    hr_approval_status = models.CharField(max_length=20, choices=[
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('not_required', 'Not Required'),
    ], default='not_required')
    hr_approval_date = models.DateTimeField(null=True, blank=True)
    hr_comments = models.TextField(blank=True)
    
    # Final approval
    final_approver = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='final_leave_approvals')
    final_approval_date = models.DateTimeField(null=True, blank=True)
    
    # Cancellation
    is_cancelled = models.BooleanField(default=False)
    cancelled_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='cancelled_leaves')
    cancellation_date = models.DateTimeField(null=True, blank=True)
    cancellation_reason = models.TextField(blank=True)
    
    # Documents
    supporting_document = models.FileField(upload_to='leave_documents/', null=True, blank=True)
    medical_certificate = models.FileField(upload_to='medical_certificates/', null=True, blank=True)
    
    class Meta:
        verbose_name = _('Leave Application')
        verbose_name_plural = _('Leave Applications')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.application_id} - {self.employee.employee_id} - {self.leave_type.name}"
    
    def save(self, *args, **kwargs):
        if not self.application_id:
            self.application_id = self.generate_application_id()
        super().save(*args, **kwargs)
    
    def generate_application_id(self):
        """Generate unique application ID"""
        from datetime import datetime
        year = datetime.now().year
        count = LeaveApplication.objects.filter(created_at__year=year).count() + 1
        return f"LA{year}{count:04d}"
    
    def calculate_total_days(self):
        """Calculate total leave days"""
        if self.duration_type == 'full_day':
            # Count only working days
            total_days = 0
            current_date = self.start_date
            while current_date <= self.end_date:
                # Check if it's a working day (not weekend/holiday)
                if self.is_working_day(current_date):
                    total_days += 1
                current_date += timedelta(days=1)
            self.total_days = total_days
        elif self.duration_type in ['half_day_morning', 'half_day_afternoon']:
            self.total_days = 0.5
        elif self.duration_type == 'hourly' and self.total_hours:
            # Convert hours to days (assuming 8 hours = 1 day)
            self.total_days = self.total_hours / 8
        
        self.save()
    
    def is_working_day(self, check_date):
        """Check if given date is a working day"""
        # Check if it's a weekend
        if check_date.weekday() >= 5:  # Saturday=5, Sunday=6
            return False
        
        # Check if it's a holiday
        from core.models import Holiday
        if Holiday.objects.filter(
            date=check_date,
            location=self.employee.location,
            is_active=True
        ).exists():
            return False
        
        return True
    
    def can_be_cancelled(self):
        """Check if leave can be cancelled"""
        if self.status in ['cancelled', 'rejected', 'expired']:
            return False
        if self.start_date <= date.today():
            return False
        return True


class LeaveApprovalWorkflow(TimeStampedModel):
    """Leave approval workflow configuration"""
    
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE, related_name='approval_workflows')
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='leave_workflows', null=True, blank=True)
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE, related_name='leave_workflows', null=True, blank=True)
    
    # Approval levels
    requires_manager_approval = models.BooleanField(default=True)
    requires_hr_approval = models.BooleanField(default=False)
    hr_approval_days_threshold = models.IntegerField(default=5)  # Require HR approval for leaves > X days
    
    # Auto-approval settings
    auto_approve_enabled = models.BooleanField(default=False)
    auto_approve_days_threshold = models.IntegerField(default=2)
    
    # Escalation settings
    escalation_enabled = models.BooleanField(default=False)
    escalation_hours = models.IntegerField(default=24)
    escalation_to = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Leave Approval Workflow')
        verbose_name_plural = _('Leave Approval Workflows')
    
    def __str__(self):
        return f"{self.leave_type.name} - Workflow"


class LeaveEncashment(TimeStampedModel):
    """Leave encashment requests"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('processed', 'Processed'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='leave_encashments')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE)
    year = models.IntegerField()
    
    days_to_encash = models.DecimalField(max_digits=4, decimal_places=2)
    rate_per_day = models.DecimalField(max_digits=8, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    processed_date = models.DateTimeField(null=True, blank=True)
    
    comments = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Leave Encashment')
        verbose_name_plural = _('Leave Encashments')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.leave_type.name} - {self.days_to_encash} days"


class LeaveCalendar(TimeStampedModel):
    """Leave calendar for team/department view"""
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE)
    leave_application = models.ForeignKey(LeaveApplication, on_delete=models.CASCADE)
    date = models.DateField()
    duration = models.CharField(max_length=20, choices=LeaveApplication.LEAVE_DURATION_CHOICES)
    
    class Meta:
        verbose_name = _('Leave Calendar')
        verbose_name_plural = _('Leave Calendar')
        unique_together = ['employee', 'date']
        ordering = ['date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.date}"


class CompensatoryOff(TimeStampedModel):
    """Compensatory off requests for overtime work"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('availed', 'Availed'),
        ('expired', 'Expired'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='comp_offs')
    work_date = models.DateField(help_text="Date when overtime work was done")
    overtime_hours = models.DecimalField(max_digits=4, decimal_places=2)
    reason_for_overtime = models.TextField()
    
    comp_off_days = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    expiry_date = models.DateField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    
    # When comp-off is availed
    availed_date = models.DateField(null=True, blank=True)
    leave_application = models.ForeignKey(LeaveApplication, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        verbose_name = _('Compensatory Off')
        verbose_name_plural = _('Compensatory Offs')
        ordering = ['-work_date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.work_date} - {self.comp_off_days} days"
