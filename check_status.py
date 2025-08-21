#!/usr/bin/env python3
import subprocess
import time

print("🔍 HRMS Server Status Check")
print("=" * 40)

# Check if server process is running
try:
    result = subprocess.run(['pgrep', '-f', 'python3 manage.py runserver'], 
                          capture_output=True, text=True)
    if result.returncode == 0:
        pid = result.stdout.strip()
        print(f"✅ Server Process: Running (PID: {pid})")
    else:
        print("❌ Server Process: Not running")
except Exception as e:
    print(f"❌ Process check failed: {e}")

# Check if port 8000 is listening
try:
    result = subprocess.run(['netstat', '-tln'], capture_output=True, text=True)
    if ':8000' in result.stdout:
        print("✅ Port 8000: Listening")
    else:
        print("❌ Port 8000: Not listening")
except Exception as e:
    print(f"❌ Port check failed: {e}")

print("\n🌐 Access URLs:")
print("• Main Application: http://192.168.2.128:8000/")
print("• Admin Panel: http://192.168.2.128:8000/admin/")
print("• Login Page: http://192.168.2.128:8000/dashboard/login/")

print("\n🔐 Login Credentials:")
print("• Super Admin: admin / admin123")
print("• HR Admin: hr_admin / hrpass123")
print("• Employee: employee1 / employee123")

print("\n📝 Note: Server is configured to accept connections from any IP address")
print("=" * 40)
