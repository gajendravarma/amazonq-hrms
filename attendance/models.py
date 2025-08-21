from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import TimeStampedModel
from datetime import datetime, time, timedelta

class WorkSchedule(TimeStampedModel):
    """Work schedule templates"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Standard working hours
    start_time = models.TimeField(default=time(9, 0))
    end_time = models.TimeField(default=time(18, 0))
    break_duration_minutes = models.IntegerField(default=60)
    
    # Working days (Monday=0, Sunday=6)
    monday = models.BooleanField(default=True)
    tuesday = models.BooleanField(default=True)
    wednesday = models.BooleanField(default=True)
    thursday = models.BooleanField(default=True)
    friday = models.BooleanField(default=True)
    saturday = models.BooleanField(default=False)
    sunday = models.BooleanField(default=False)
    
    # Flexibility settings
    flexible_hours = models.BooleanField(default=False)
    core_hours_start = models.TimeField(null=True, blank=True)
    core_hours_end = models.TimeField(null=True, blank=True)
    max_early_checkin_minutes = models.IntegerField(default=60)
    max_late_checkout_minutes = models.IntegerField(default=120)
    
    # Grace period and overtime
    grace_period_minutes = models.IntegerField(default=15)
    overtime_threshold_minutes = models.IntegerField(default=480)  # 8 hours
    
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='work_schedules')
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = _('Work Schedule')
        verbose_name_plural = _('Work Schedules')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.start_time} - {self.end_time})"
    
    @property
    def total_work_hours(self):
        """Calculate total work hours per day"""
        start_datetime = datetime.combine(datetime.today(), self.start_time)
        end_datetime = datetime.combine(datetime.today(), self.end_time)
        if end_datetime < start_datetime:
            end_datetime += timedelta(days=1)
        
        total_minutes = (end_datetime - start_datetime).total_seconds() / 60
        work_minutes = total_minutes - self.break_duration_minutes
        return work_minutes / 60
    
    def get_working_days(self):
        """Get list of working days"""
        days = []
        if self.monday: days.append(0)
        if self.tuesday: days.append(1)
        if self.wednesday: days.append(2)
        if self.thursday: days.append(3)
        if self.friday: days.append(4)
        if self.saturday: days.append(5)
        if self.sunday: days.append(6)
        return days


class AttendanceRecord(TimeStampedModel):
    """Daily attendance records"""
    
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('half_day', 'Half Day'),
        ('late', 'Late'),
        ('on_leave', 'On Leave'),
        ('holiday', 'Holiday'),
        ('weekend', 'Weekend'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='attendance_records')
    date = models.DateField()
    
    # Check-in/Check-out times
    check_in_time = models.DateTimeField(null=True, blank=True)
    check_out_time = models.DateTimeField(null=True, blank=True)
    
    # Break times
    break_start_time = models.DateTimeField(null=True, blank=True)
    break_end_time = models.DateTimeField(null=True, blank=True)
    total_break_minutes = models.IntegerField(default=0)
    
    # Calculated fields
    total_work_hours = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    overtime_hours = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    late_minutes = models.IntegerField(default=0)
    early_departure_minutes = models.IntegerField(default=0)
    
    # Status and notes
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='present')
    notes = models.TextField(blank=True)
    is_regularized = models.BooleanField(default=False)
    regularized_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='regularized_attendance')
    regularization_reason = models.TextField(blank=True)
    
    # Location tracking
    check_in_location = models.CharField(max_length=200, blank=True)
    check_out_location = models.CharField(max_length=200, blank=True)
    check_in_ip = models.GenericIPAddressField(null=True, blank=True)
    check_out_ip = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Attendance Record')
        verbose_name_plural = _('Attendance Records')
        unique_together = ['employee', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.date} - {self.status}"
    
    def calculate_work_hours(self):
        """Calculate total work hours"""
        if self.check_in_time and self.check_out_time:
            total_time = self.check_out_time - self.check_in_time
            total_minutes = total_time.total_seconds() / 60
            work_minutes = total_minutes - self.total_break_minutes
            self.total_work_hours = max(0, work_minutes / 60)
            
            # Calculate overtime
            schedule = self.employee.work_schedule
            if schedule:
                standard_minutes = schedule.overtime_threshold_minutes
                if work_minutes > standard_minutes:
                    self.overtime_hours = (work_minutes - standard_minutes) / 60
                else:
                    self.overtime_hours = 0
        
        self.save()
    
    def get_location_summary(self, location_type='check_in'):
        """Get a summary of the location (address only, without coordinates)"""
        location = self.check_in_location if location_type == 'check_in' else self.check_out_location
        if location and '(' in location:
            return location.split('(')[0].strip()
        return location or 'Unknown Location'
    
    def get_coordinates(self, location_type='check_in'):
        """Extract coordinates from location string"""
        location = self.check_in_location if location_type == 'check_in' else self.check_out_location
        if location and 'Lat:' in location and 'Lng:' in location:
            try:
                # Extract coordinates from format: "Address (Lat: 12.345, Lng: 67.890)"
                coord_part = location.split('(')[1].split(')')[0]
                lat_part = coord_part.split('Lat:')[1].split(',')[0].strip()
                lng_part = coord_part.split('Lng:')[1].strip()
                return {'latitude': float(lat_part), 'longitude': float(lng_part)}
            except (IndexError, ValueError):
                pass
        return None
    
    @property
    def is_late(self):
        """Check if employee was late for check-in"""
        if not self.check_in_time or not self.employee.work_schedule:
            return False
        
        schedule = self.employee.work_schedule
        expected_time = datetime.combine(self.date, schedule.start_time)
        expected_time = timezone.make_aware(expected_time)
        
        # Add grace period
        grace_minutes = schedule.grace_period_minutes
        expected_time_with_grace = expected_time + timedelta(minutes=grace_minutes)
        
        return self.check_in_time > expected_time_with_grace
    
    @property
    def is_early_departure(self):
        """Check if employee left early"""
        if not self.check_out_time or not self.employee.work_schedule:
            return False
        
        schedule = self.employee.work_schedule
        expected_time = datetime.combine(self.date, schedule.end_time)
        expected_time = timezone.make_aware(expected_time)
        
        return self.check_out_time < expected_time


class AttendanceRegularization(TimeStampedModel):
    """Attendance regularization requests"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    REQUEST_TYPES = [
        ('missing_checkin', 'Missing Check-in'),
        ('missing_checkout', 'Missing Check-out'),
        ('wrong_time', 'Wrong Time Entry'),
        ('system_error', 'System Error'),
        ('forgot_to_mark', 'Forgot to Mark'),
        ('other', 'Other'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='regularization_requests')
    attendance_record = models.ForeignKey(AttendanceRecord, on_delete=models.CASCADE, related_name='regularization_requests')
    
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    requested_check_in = models.DateTimeField(null=True, blank=True)
    requested_check_out = models.DateTimeField(null=True, blank=True)
    reason = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_regularizations')
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_comments = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Attendance Regularization')
        verbose_name_plural = _('Attendance Regularizations')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.attendance_record.date} - {self.status}"


class ShiftAssignment(TimeStampedModel):
    """Employee shift assignments"""
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='shift_assignments')
    work_schedule = models.ForeignKey(WorkSchedule, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_permanent = models.BooleanField(default=True)
    assigned_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Shift Assignment')
        verbose_name_plural = _('Shift Assignments')
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.work_schedule.name}"


class OvertimeRequest(TimeStampedModel):
    """Overtime work requests"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='overtime_requests')
    date = models.DateField()
    planned_start_time = models.TimeField()
    planned_end_time = models.TimeField()
    planned_hours = models.DecimalField(max_digits=4, decimal_places=2)
    reason = models.TextField()
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_overtime')
    approval_date = models.DateTimeField(null=True, blank=True)
    approval_comments = models.TextField(blank=True)
    
    # Actual overtime (filled after completion)
    actual_hours = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    completion_notes = models.TextField(blank=True)
    
    class Meta:
        verbose_name = _('Overtime Request')
        verbose_name_plural = _('Overtime Requests')
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.date} - {self.planned_hours}h"


class AttendanceDevice(TimeStampedModel):
    """Biometric/RFID devices for attendance"""
    
    DEVICE_TYPES = [
        ('biometric', 'Biometric'),
        ('rfid', 'RFID'),
        ('face_recognition', 'Face Recognition'),
        ('mobile_app', 'Mobile App'),
        ('web_portal', 'Web Portal'),
    ]
    
    name = models.CharField(max_length=100)
    device_type = models.CharField(max_length=20, choices=DEVICE_TYPES)
    device_id = models.CharField(max_length=50, unique=True)
    location = models.ForeignKey('core.Location', on_delete=models.CASCADE, related_name='attendance_devices')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    mac_address = models.CharField(max_length=17, blank=True)
    is_active = models.BooleanField(default=True)
    last_sync = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Attendance Device')
        verbose_name_plural = _('Attendance Devices')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.device_type})"


class AttendanceLog(TimeStampedModel):
    """Raw attendance logs from devices"""
    
    LOG_TYPES = [
        ('check_in', 'Check In'),
        ('check_out', 'Check Out'),
        ('break_start', 'Break Start'),
        ('break_end', 'Break End'),
    ]
    
    employee = models.ForeignKey('employees.Employee', on_delete=models.CASCADE, related_name='attendance_logs')
    device = models.ForeignKey(AttendanceDevice, on_delete=models.CASCADE, related_name='logs')
    timestamp = models.DateTimeField()
    log_type = models.CharField(max_length=20, choices=LOG_TYPES)
    is_processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = _('Attendance Log')
        verbose_name_plural = _('Attendance Logs')
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.timestamp} - {self.log_type}"
