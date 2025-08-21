from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.views.decorators.http import require_http_methods
import json
from datetime import date
from .models import AttendanceRecord

@login_required
@csrf_exempt
@require_http_methods(["POST"])
def mark_attendance_api(request):
    """API endpoint for marking attendance with location data"""
    try:
        employee = request.user.employee_profile
    except:
        return JsonResponse({'success': False, 'error': 'Employee profile not found'})
    
    try:
        data = json.loads(request.body)
        action = data.get('action')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        address = data.get('address', 'Unknown Location')
        
        today = date.today()
        
        # Format location string
        location_str = address
        if latitude and longitude:
            location_str = f"{address} (Lat: {latitude}, Lng: {longitude})"
        
        # Get or create today's attendance record
        attendance, created = AttendanceRecord.objects.get_or_create(
            employee=employee,
            date=today,
            defaults={
                'status': 'absent'
            }
        )
        
        current_time = timezone.now()
        
        if action == 'check_in':
            if attendance.check_in_time:
                return JsonResponse({
                    'success': False, 
                    'error': 'Already checked in today',
                    'check_in_time': attendance.check_in_time.strftime('%H:%M')
                })
            
            attendance.check_in_time = current_time
            attendance.status = 'present'
            attendance.check_in_location = location_str
            attendance.check_in_ip = request.META.get('REMOTE_ADDR')
            attendance.save()
            
            return JsonResponse({
                'success': True,
                'message': f'Check-in recorded at {current_time.strftime("%H:%M")}',
                'check_in_time': current_time.strftime('%H:%M'),
                'location': address
            })
            
        elif action == 'check_out':
            if not attendance.check_in_time:
                return JsonResponse({
                    'success': False,
                    'error': 'Please check in first'
                })
            
            if attendance.check_out_time:
                return JsonResponse({
                    'success': False,
                    'error': 'Already checked out today',
                    'check_out_time': attendance.check_out_time.strftime('%H:%M')
                })
            
            attendance.check_out_time = current_time
            attendance.check_out_location = location_str
            attendance.check_out_ip = request.META.get('REMOTE_ADDR')
            attendance.calculate_work_hours()
            
            return JsonResponse({
                'success': True,
                'message': f'Check-out recorded at {current_time.strftime("%H:%M")}',
                'check_out_time': current_time.strftime('%H:%M'),
                'work_hours': float(attendance.total_work_hours),
                'location': address
            })
            
        elif action == 'break_start':
            if not attendance.check_in_time:
                return JsonResponse({
                    'success': False,
                    'error': 'Please check in first'
                })
            
            if attendance.break_start_time and not attendance.break_end_time:
                return JsonResponse({
                    'success': False,
                    'error': 'Break is already active'
                })
            
            attendance.break_start_time = current_time
            attendance.save()
            
            return JsonResponse({
                'success': True,
                'message': f'Break started at {current_time.strftime("%H:%M")}',
                'break_start_time': current_time.strftime('%H:%M')
            })
            
        elif action == 'break_end':
            if not attendance.break_start_time:
                return JsonResponse({
                    'success': False,
                    'error': 'No active break to end'
                })
            
            if attendance.break_end_time:
                return JsonResponse({
                    'success': False,
                    'error': 'Break already ended'
                })
            
            attendance.break_end_time = current_time
            break_duration = attendance.break_end_time - attendance.break_start_time
            break_minutes = int(break_duration.total_seconds() / 60)
            attendance.total_break_minutes += break_minutes
            attendance.save()
            
            return JsonResponse({
                'success': True,
                'message': f'Break ended at {current_time.strftime("%H:%M")}',
                'break_end_time': current_time.strftime('%H:%M'),
                'break_duration': break_minutes
            })
        
        else:
            return JsonResponse({
                'success': False,
                'error': 'Invalid action'
            })
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

@login_required
def get_attendance_status(request):
    """Get current attendance status"""
    try:
        employee = request.user.employee_profile
        today = date.today()
        
        attendance = AttendanceRecord.objects.filter(
            employee=employee,
            date=today
        ).first()
        
        if not attendance:
            return JsonResponse({
                'status': 'not_marked',
                'can_check_in': True,
                'can_check_out': False,
                'can_start_break': False,
                'can_end_break': False
            })
        
        return JsonResponse({
            'status': attendance.status,
            'check_in_time': attendance.check_in_time.strftime('%H:%M') if attendance.check_in_time else None,
            'check_out_time': attendance.check_out_time.strftime('%H:%M') if attendance.check_out_time else None,
            'break_start_time': attendance.break_start_time.strftime('%H:%M') if attendance.break_start_time else None,
            'break_end_time': attendance.break_end_time.strftime('%H:%M') if attendance.break_end_time else None,
            'work_hours': float(attendance.total_work_hours) if attendance.total_work_hours else 0,
            'break_minutes': attendance.total_break_minutes,
            'can_check_in': not attendance.check_in_time,
            'can_check_out': attendance.check_in_time and not attendance.check_out_time,
            'can_start_break': attendance.check_in_time and not attendance.break_start_time,
            'can_end_break': attendance.break_start_time and not attendance.break_end_time,
            'check_in_location': attendance.check_in_location,
            'check_out_location': attendance.check_out_location
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })
