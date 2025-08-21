from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import TimeStampedModel

class JobRequisition(TimeStampedModel):
    """Job requisition requests"""
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('on_hold', 'On Hold'),
        ('closed', 'Closed'),
    ]
    
    EMPLOYMENT_TYPES = [
        ('permanent', 'Permanent'),
        ('contract', 'Contract'),
        ('intern', 'Intern'),
        ('consultant', 'Consultant'),
        ('part_time', 'Part Time'),
    ]
    
    requisition_id = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=200)
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE, related_name='job_requisitions')
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='job_requisitions')
    designation = models.ForeignKey('core.Designation', on_delete=models.CASCADE, related_name='job_requisitions')
    
    # Job details
    employment_type = models.CharField(max_length=20, choices=EMPLOYMENT_TYPES, default='permanent')
    number_of_positions = models.IntegerField(default=1)
    reporting_manager = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='job_requisitions')
    
    # Requirements
    job_description = models.TextField()
    required_skills = models.TextField()
    preferred_skills = models.TextField(blank=True)
    min_experience_years = models.IntegerField(default=0)
    max_experience_years = models.IntegerField(default=20)
    education_requirements = models.TextField(blank=True)
    
    # Compensation
    min_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    max_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_currency = models.CharField(max_length=3, default='USD')
    
    # Timeline
    expected_joining_date = models.DateField(null=True, blank=True)
    application_deadline = models.DateField(null=True, blank=True)
    
    # Status and priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Approval workflow
    requested_by = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='requested_requisitions')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_requisitions')
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_comments = models.TextField(blank=True)
    
    # Recruitment team assignment
    assigned_recruiter = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_requisitions')
    
    class Meta:
        verbose_name = _('Job Requisition')
        verbose_name_plural = _('Job Requisitions')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.requisition_id} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.requisition_id:
            self.requisition_id = self.generate_requisition_id()
        super().save(*args, **kwargs)
    
    def generate_requisition_id(self):
        """Generate unique requisition ID"""
        from datetime import datetime
        year = datetime.now().year
        count = JobRequisition.objects.filter(created_at__year=year).count() + 1
        return f"JR{year}{count:04d}"


class JobPosting(TimeStampedModel):
    """Published job postings"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('closed', 'Closed'),
        ('expired', 'Expired'),
    ]
    
    job_requisition = models.ForeignKey(JobRequisition, on_delete=models.CASCADE, related_name='job_postings')
    posting_id = models.CharField(max_length=20, unique=True)
    
    # Posting details
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField()
    benefits = models.TextField(blank=True)
    
    # Publishing settings
    is_internal_posting = models.BooleanField(default=False)
    is_external_posting = models.BooleanField(default=True)
    
    # External job boards
    post_to_company_website = models.BooleanField(default=True)
    post_to_job_boards = models.JSONField(default=list, blank=True)  # List of job board names
    
    # Timeline
    posting_date = models.DateTimeField(null=True, blank=True)
    expiry_date = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Analytics
    view_count = models.IntegerField(default=0)
    application_count = models.IntegerField(default=0)
    
    class Meta:
        verbose_name = _('Job Posting')
        verbose_name_plural = _('Job Postings')
        ordering = ['-posting_date']
    
    def __str__(self):
        return f"{self.posting_id} - {self.title}"
    
    def save(self, *args, **kwargs):
        if not self.posting_id:
            self.posting_id = self.generate_posting_id()
        super().save(*args, **kwargs)
    
    def generate_posting_id(self):
        """Generate unique posting ID"""
        from datetime import datetime
        year = datetime.now().year
        count = JobPosting.objects.filter(created_at__year=year).count() + 1
        return f"JP{year}{count:04d}"


class Candidate(TimeStampedModel):
    """Job candidates/applicants"""
    
    SOURCE_CHOICES = [
        ('company_website', 'Company Website'),
        ('job_board', 'Job Board'),
        ('referral', 'Employee Referral'),
        ('linkedin', 'LinkedIn'),
        ('recruitment_agency', 'Recruitment Agency'),
        ('campus_hiring', 'Campus Hiring'),
        ('walk_in', 'Walk-in'),
        ('social_media', 'Social Media'),
        ('other', 'Other'),
    ]
    
    # Personal information
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    alternate_phone = models.CharField(max_length=15, blank=True)
    
    # Address
    current_address = models.TextField(blank=True)
    permanent_address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    
    # Professional information
    current_designation = models.CharField(max_length=100, blank=True)
    current_company = models.CharField(max_length=200, blank=True)
    total_experience_years = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    relevant_experience_years = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    
    # Salary information
    current_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    expected_salary = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_currency = models.CharField(max_length=3, default='USD')
    
    # Availability
    notice_period_days = models.IntegerField(default=30)
    earliest_joining_date = models.DateField(null=True, blank=True)
    
    # Documents
    resume = models.FileField(upload_to='candidate_resumes/', null=True, blank=True)
    cover_letter = models.FileField(upload_to='candidate_cover_letters/', null=True, blank=True)
    portfolio_url = models.URLField(blank=True)
    linkedin_profile = models.URLField(blank=True)
    
    # Source tracking
    source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default='company_website')
    source_details = models.CharField(max_length=200, blank=True)
    referred_by = models.ForeignKey('employees.Employee', on_delete=models.SET_NULL, null=True, blank=True, related_name='referrals')
    
    # Skills and qualifications
    skills = models.TextField(blank=True)
    education_details = models.TextField(blank=True)
    certifications = models.TextField(blank=True)
    
    # Consent and privacy
    consent_to_process_data = models.BooleanField(default=False)
    consent_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Candidate')
        verbose_name_plural = _('Candidates')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class JobApplication(TimeStampedModel):
    """Job applications by candidates"""
    
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('screening', 'Screening'),
        ('shortlisted', 'Shortlisted'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('interviewed', 'Interviewed'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
        ('offer_extended', 'Offer Extended'),
        ('offer_accepted', 'Offer Accepted'),
        ('offer_declined', 'Offer Declined'),
        ('joined', 'Joined'),
    ]
    
    application_id = models.CharField(max_length=20, unique=True)
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name='applications')
    
    # Application details
    application_date = models.DateTimeField(auto_now_add=True)
    cover_letter_text = models.TextField(blank=True)
    
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='applied')
    current_stage = models.CharField(max_length=100, blank=True)
    
    # Screening and evaluation
    screening_score = models.IntegerField(null=True, blank=True, help_text="Score out of 100")
    screening_notes = models.TextField(blank=True)
    screened_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='screened_applications')
    screening_date = models.DateTimeField(null=True, blank=True)
    
    # Overall evaluation
    overall_rating = models.IntegerField(null=True, blank=True, help_text="Rating out of 5")
    evaluation_notes = models.TextField(blank=True)
    
    # Assignment
    assigned_recruiter = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_applications')
    
    class Meta:
        verbose_name = _('Job Application')
        verbose_name_plural = _('Job Applications')
        unique_together = ['job_posting', 'candidate']
        ordering = ['-application_date']
    
    def __str__(self):
        return f"{self.application_id} - {self.candidate.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.application_id:
            self.application_id = self.generate_application_id()
        super().save(*args, **kwargs)
    
    def generate_application_id(self):
        """Generate unique application ID"""
        from datetime import datetime
        year = datetime.now().year
        count = JobApplication.objects.filter(created_at__year=year).count() + 1
        return f"JA{year}{count:04d}"


class InterviewRound(TimeStampedModel):
    """Interview round configurations"""
    
    ROUND_TYPES = [
        ('phone_screening', 'Phone Screening'),
        ('technical', 'Technical Interview'),
        ('hr', 'HR Interview'),
        ('managerial', 'Managerial Interview'),
        ('panel', 'Panel Interview'),
        ('group_discussion', 'Group Discussion'),
        ('presentation', 'Presentation'),
        ('assessment', 'Assessment/Test'),
        ('final', 'Final Interview'),
    ]
    
    job_requisition = models.ForeignKey(JobRequisition, on_delete=models.CASCADE, related_name='interview_rounds')
    name = models.CharField(max_length=100)
    round_type = models.CharField(max_length=30, choices=ROUND_TYPES)
    sequence_order = models.IntegerField(default=1)
    
    # Round details
    description = models.TextField(blank=True)
    duration_minutes = models.IntegerField(default=60)
    is_mandatory = models.BooleanField(default=True)
    
    # Evaluation criteria
    evaluation_criteria = models.JSONField(default=list, blank=True)
    passing_score = models.IntegerField(default=60, help_text="Minimum score to pass this round")
    
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Interview Round')
        verbose_name_plural = _('Interview Rounds')
        ordering = ['sequence_order']
        unique_together = ['job_requisition', 'sequence_order']
    
    def __str__(self):
        return f"{self.job_requisition.title} - {self.name}"


class Interview(TimeStampedModel):
    """Scheduled interviews"""
    
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('rescheduled', 'Rescheduled'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]
    
    MODE_CHOICES = [
        ('in_person', 'In Person'),
        ('video_call', 'Video Call'),
        ('phone_call', 'Phone Call'),
        ('online_test', 'Online Test'),
    ]
    
    application = models.ForeignKey(JobApplication, on_delete=models.CASCADE, related_name='interviews')
    interview_round = models.ForeignKey(InterviewRound, on_delete=models.CASCADE, related_name='interviews')
    
    # Scheduling details
    scheduled_date = models.DateTimeField()
    duration_minutes = models.IntegerField(default=60)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES, default='in_person')
    location = models.CharField(max_length=200, blank=True)
    meeting_link = models.URLField(blank=True)
    
    # Participants
    interviewers = models.ManyToManyField('accounts.User', related_name='conducted_interviews')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    
    # Rescheduling
    original_date = models.DateTimeField(null=True, blank=True)
    reschedule_reason = models.TextField(blank=True)
    reschedule_count = models.IntegerField(default=0)
    
    # Instructions and notes
    instructions_for_candidate = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Interview')
        verbose_name_plural = _('Interviews')
        ordering = ['scheduled_date']
    
    def __str__(self):
        return f"{self.application.candidate.full_name} - {self.interview_round.name}"


class InterviewFeedback(TimeStampedModel):
    """Interview feedback from interviewers"""
    
    RECOMMENDATION_CHOICES = [
        ('strong_hire', 'Strong Hire'),
        ('hire', 'Hire'),
        ('maybe', 'Maybe'),
        ('no_hire', 'No Hire'),
        ('strong_no_hire', 'Strong No Hire'),
    ]
    
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, related_name='feedback')
    interviewer = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='interview_feedback')
    
    # Scores (out of 5)
    technical_skills = models.IntegerField(null=True, blank=True)
    communication_skills = models.IntegerField(null=True, blank=True)
    problem_solving = models.IntegerField(null=True, blank=True)
    cultural_fit = models.IntegerField(null=True, blank=True)
    overall_impression = models.IntegerField(null=True, blank=True)
    
    # Detailed feedback
    strengths = models.TextField(blank=True)
    weaknesses = models.TextField(blank=True)
    detailed_feedback = models.TextField(blank=True)
    
    # Recommendation
    recommendation = models.CharField(max_length=20, choices=RECOMMENDATION_CHOICES)
    recommendation_notes = models.TextField(blank=True)
    
    # Custom evaluation criteria scores
    custom_scores = models.JSONField(default=dict, blank=True)
    
    is_submitted = models.BooleanField(default=False)
    submitted_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Interview Feedback')
        verbose_name_plural = _('Interview Feedback')
        unique_together = ['interview', 'interviewer']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.interview.application.candidate.full_name} - {self.interviewer.get_full_name()}"


class JobOffer(TimeStampedModel):
    """Job offers extended to candidates"""
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
        ('expired', 'Expired'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    application = models.OneToOneField(JobApplication, on_delete=models.CASCADE, related_name='job_offer')
    offer_id = models.CharField(max_length=20, unique=True)
    
    # Offer details
    designation = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    reporting_manager = models.CharField(max_length=100)
    
    # Compensation
    annual_salary = models.DecimalField(max_digits=12, decimal_places=2)
    monthly_salary = models.DecimalField(max_digits=12, decimal_places=2)
    salary_currency = models.CharField(max_length=3, default='USD')
    
    # Additional benefits
    benefits = models.JSONField(default=dict, blank=True)
    joining_bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Timeline
    offer_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField()
    expected_joining_date = models.DateField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Response tracking
    candidate_response_date = models.DateTimeField(null=True, blank=True)
    candidate_comments = models.TextField(blank=True)
    
    # Negotiation
    is_negotiable = models.BooleanField(default=True)
    negotiation_notes = models.TextField(blank=True)
    
    # Documents
    offer_letter = models.FileField(upload_to='offer_letters/', null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True)
    approval_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Job Offer')
        verbose_name_plural = _('Job Offers')
        ordering = ['-offer_date']
    
    def __str__(self):
        return f"{self.offer_id} - {self.application.candidate.full_name}"
    
    def save(self, *args, **kwargs):
        if not self.offer_id:
            self.offer_id = self.generate_offer_id()
        super().save(*args, **kwargs)
    
    def generate_offer_id(self):
        """Generate unique offer ID"""
        from datetime import datetime
        year = datetime.now().year
        count = JobOffer.objects.filter(created_at__year=year).count() + 1
        return f"JO{year}{count:04d}"


class OnboardingChecklist(TimeStampedModel):
    """Onboarding checklist for new hires"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('not_applicable', 'Not Applicable'),
    ]
    
    job_offer = models.OneToOneField(JobOffer, on_delete=models.CASCADE, related_name='onboarding_checklist')
    
    # Pre-joining tasks
    background_verification = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    medical_checkup = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    document_collection = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # First day tasks
    workspace_setup = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    it_equipment_allocation = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    id_card_generation = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    system_access_creation = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Orientation tasks
    company_orientation = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    department_introduction = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    buddy_assignment = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # HR tasks
    employee_handbook_provided = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    policy_acknowledgment = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    bank_account_setup = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Custom tasks
    custom_tasks = models.JSONField(default=list, blank=True)
    
    # Completion tracking
    overall_completion_percentage = models.IntegerField(default=0)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    # Assignment
    assigned_hr = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='onboarding_assignments')
    
    class Meta:
        verbose_name = _('Onboarding Checklist')
        verbose_name_plural = _('Onboarding Checklists')
    
    def __str__(self):
        return f"Onboarding - {self.job_offer.application.candidate.full_name}"
