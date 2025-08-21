from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import TimeStampedModel

class Employee(TimeStampedModel):
    """Extended employee information"""
    
    EMPLOYMENT_STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('terminated', 'Terminated'),
        ('resigned', 'Resigned'),
        ('on_leave', 'On Leave'),
    ]
    
    EMPLOYMENT_TYPE_CHOICES = [
        ('permanent', 'Permanent'),
        ('contract', 'Contract'),
        ('intern', 'Intern'),
        ('consultant', 'Consultant'),
        ('part_time', 'Part Time'),
    ]
    
    user = models.OneToOneField('accounts.User', on_delete=models.CASCADE, related_name='employee_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    
    # Employment Details
    date_of_joining = models.DateField()
    date_of_confirmation = models.DateField(null=True, blank=True)
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPE_CHOICES, default='permanent')
    employment_status = models.CharField(max_length=20, choices=EMPLOYMENT_STATUS_CHOICES, default='active')
    probation_period_months = models.IntegerField(default=6)
    notice_period_days = models.IntegerField(default=30)
    
    # Job Details
    designation = models.ForeignKey('core.Designation', on_delete=models.PROTECT)
    department = models.ForeignKey('core.Department', on_delete=models.PROTECT)
    location = models.ForeignKey('core.Location', on_delete=models.PROTECT)
    reporting_manager = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='direct_reports')
    
    # Salary Information
    current_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_currency = models.CharField(max_length=3, default='USD')
    
    # Work Schedule
    work_schedule = models.ForeignKey('attendance.WorkSchedule', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Exit Details
    last_working_day = models.DateField(null=True, blank=True)
    exit_reason = models.TextField(blank=True)
    exit_interview_completed = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = _('Employee')
        verbose_name_plural = _('Employees')
        ordering = ['employee_id']
    
    def __str__(self):
        return f"{self.employee_id} - {self.user.get_full_name()}"
    
    @property
    def is_active(self):
        return self.employment_status == 'active'
    
    @property
    def years_of_service(self):
        from datetime import date
        if self.last_working_day:
            end_date = self.last_working_day
        else:
            end_date = date.today()
        return (end_date - self.date_of_joining).days / 365.25


class EmployeeDocument(TimeStampedModel):
    """Employee documents storage"""
    
    DOCUMENT_TYPES = [
        ('resume', 'Resume'),
        ('offer_letter', 'Offer Letter'),
        ('joining_letter', 'Joining Letter'),
        ('id_proof', 'ID Proof'),
        ('address_proof', 'Address Proof'),
        ('education_certificate', 'Education Certificate'),
        ('experience_letter', 'Experience Letter'),
        ('salary_slip', 'Salary Slip'),
        ('appraisal', 'Appraisal Document'),
        ('contract', 'Contract'),
        ('other', 'Other'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=30, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='employee_documents/')
    uploaded_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    is_confidential = models.BooleanField(default=False)
    expiry_date = models.DateField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Employee Document')
        verbose_name_plural = _('Employee Documents')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.title}"


class EmployeeEducation(TimeStampedModel):
    """Employee education details"""
    
    EDUCATION_LEVELS = [
        ('high_school', 'High School'),
        ('diploma', 'Diploma'),
        ('bachelor', 'Bachelor\'s Degree'),
        ('master', 'Master\'s Degree'),
        ('doctorate', 'Doctorate'),
        ('certification', 'Professional Certification'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='education')
    level = models.CharField(max_length=20, choices=EDUCATION_LEVELS)
    institution = models.CharField(max_length=200)
    degree = models.CharField(max_length=100)
    field_of_study = models.CharField(max_length=100)
    start_year = models.IntegerField()
    end_year = models.IntegerField(null=True, blank=True)
    grade_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_completed = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Employee Education')
        verbose_name_plural = _('Employee Education')
        ordering = ['-end_year']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.degree}"


class EmployeeExperience(TimeStampedModel):
    """Employee work experience"""
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='experience')
    company_name = models.CharField(max_length=200)
    designation = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_current = models.BooleanField(default=False)
    job_description = models.TextField(blank=True)
    salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    reason_for_leaving = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Employee Experience')
        verbose_name_plural = _('Employee Experience')
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.company_name}"


class EmployeeSkill(TimeStampedModel):
    """Employee skills and competencies"""
    
    SKILL_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='skills')
    skill_name = models.CharField(max_length=100)
    skill_category = models.CharField(max_length=50, blank=True)
    proficiency_level = models.CharField(max_length=20, choices=SKILL_LEVELS)
    years_of_experience = models.IntegerField(default=0)
    is_certified = models.BooleanField(default=False)
    certification_details = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Employee Skill')
        verbose_name_plural = _('Employee Skills')
        unique_together = ['employee', 'skill_name']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.skill_name}"


class EmployeeEmergencyContact(TimeStampedModel):
    """Employee emergency contacts"""
    
    RELATIONSHIP_CHOICES = [
        ('spouse', 'Spouse'),
        ('parent', 'Parent'),
        ('sibling', 'Sibling'),
        ('child', 'Child'),
        ('friend', 'Friend'),
        ('relative', 'Relative'),
        ('other', 'Other'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='emergency_contacts')
    name = models.CharField(max_length=100)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    phone_number = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    is_primary = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = _('Emergency Contact')
        verbose_name_plural = _('Emergency Contacts')
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.name}"


class EmployeeAsset(TimeStampedModel):
    """Company assets assigned to employees"""
    
    ASSET_TYPES = [
        ('laptop', 'Laptop'),
        ('desktop', 'Desktop'),
        ('mobile', 'Mobile Phone'),
        ('tablet', 'Tablet'),
        ('monitor', 'Monitor'),
        ('keyboard', 'Keyboard'),
        ('mouse', 'Mouse'),
        ('headset', 'Headset'),
        ('chair', 'Chair'),
        ('desk', 'Desk'),
        ('id_card', 'ID Card'),
        ('access_card', 'Access Card'),
        ('vehicle', 'Vehicle'),
        ('other', 'Other'),
    ]
    
    ASSET_STATUS_CHOICES = [
        ('assigned', 'Assigned'),
        ('returned', 'Returned'),
        ('damaged', 'Damaged'),
        ('lost', 'Lost'),
        ('under_repair', 'Under Repair'),
    ]
    
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='assets')
    asset_type = models.CharField(max_length=20, choices=ASSET_TYPES)
    asset_name = models.CharField(max_length=100)
    asset_id = models.CharField(max_length=50, unique=True)
    brand = models.CharField(max_length=50, blank=True)
    model = models.CharField(max_length=50, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    purchase_date = models.DateField(null=True, blank=True)
    purchase_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    assigned_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=ASSET_STATUS_CHOICES, default='assigned')
    condition_notes = models.TextField(blank=True)
    assigned_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    
    class Meta:
        verbose_name = _('Employee Asset')
        verbose_name_plural = _('Employee Assets')
        ordering = ['-assigned_date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.asset_name} ({self.asset_id})"
