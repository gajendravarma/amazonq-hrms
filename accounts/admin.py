from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, UserProfile, UserSession

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'employee_id', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'location', 'department')
    search_fields = ('username', 'email', 'employee_id', 'first_name', 'last_name')
    
    fieldsets = UserAdmin.fieldsets + (
        ('Employee Info', {
            'fields': ('employee_id', 'role', 'phone_number', 'profile_picture', 
                      'is_active_employee', 'date_joined_company', 'location', 
                      'department', 'manager')
        }),
    )

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'designation', 'employee_type', 'work_location')
    list_filter = ('employee_type', 'gender', 'marital_status')
    search_fields = ('user__username', 'user__email', 'designation')

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time', 'logout_time', 'ip_address', 'is_active')
    list_filter = ('is_active', 'login_time')
    search_fields = ('user__username', 'ip_address')
