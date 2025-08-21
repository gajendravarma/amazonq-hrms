#!/usr/bin/env python3

print("=" * 60)
print("🏢 HRMS - USER CREDENTIALS")
print("=" * 60)

credentials = [
    ("🔑 Super Admin", "admin", "admin123", "Full system access & configuration"),
    ("👩‍💼 HR Admin", "hr_admin", "hrpass123", "HR administration & management"),
    ("👨‍💼 HR Manager", "hr_manager", "hrmanager123", "HR management & oversight"),
    ("👨‍💻 Team Lead (IT)", "team_lead_it", "teamlead123", "IT team management"),
    ("👩‍💼 Team Lead (Sales)", "team_lead_sales", "teamlead123", "Sales team management"),
    ("👤 Employee", "employee1", "employee123", "Regular employee access"),
]

print(f"{'Role':<20} | {'Username':<15} | {'Password':<12} | {'Description'}")
print("-" * 80)

for role, username, password, description in credentials:
    print(f"{role:<20} | {username:<15} | {password:<12} | {description}")

print("\n📝 Additional Information:")
print("• All other employees (EMP010-EMP029) have password: employee123")
print("• Total employees created: 25+ with complete profiles")
print("• Attendance data: Last 30 days for 15 employees")
print("• Leave applications: 10+ applications with various statuses")
print("• Payroll records: 3 months of salary data")
print("• Recruitment data: 5 job openings with candidates")
print("• Notifications: System notifications for all users")

print("\n🌐 Access URL: http://localhost:8000")
print("=" * 60)
