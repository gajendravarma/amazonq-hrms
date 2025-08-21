#!/usr/bin/env python3

import urllib.request
import urllib.error
import sys

def test_url(url, description):
    try:
        response = urllib.request.urlopen(f'http://localhost:8000{url}')
        status = response.getcode()
        if status == 200:
            print(f"✅ {description}: {url} - OK")
            return True
        else:
            print(f"⚠️  {description}: {url} - Status {status}")
            return False
    except urllib.error.HTTPError as e:
        if e.code == 302:  # Redirect (likely to login)
            print(f"🔄 {description}: {url} - Redirect (needs login)")
            return True
        else:
            print(f"❌ {description}: {url} - HTTP Error {e.code}")
            return False
    except Exception as e:
        print(f"❌ {description}: {url} - Error: {e}")
        return False

def main():
    print("Testing HRMS URLs...")
    print("=" * 50)
    
    urls_to_test = [
        ("/", "Home Page"),
        ("/dashboard/", "Dashboard"),
        ("/leave/", "Leave Management List"),
        ("/leave/pending-approvals/", "Pending Leave Approvals"),
        ("/payroll/", "Payroll List"),
        ("/payroll/process/", "Process Payroll"),
        ("/recruitment/", "Recruitment List"),
        ("/recruitment/job-openings/", "Job Openings"),
        ("/attendance/", "Attendance List"),
        ("/attendance/mark/", "Mark Attendance"),
        ("/employees/", "Employee List"),
    ]
    
    success_count = 0
    total_count = len(urls_to_test)
    
    for url, description in urls_to_test:
        if test_url(url, description):
            success_count += 1
    
    print("=" * 50)
    print(f"Results: {success_count}/{total_count} URLs working")
    
    if success_count == total_count:
        print("🎉 All URLs are working!")
    else:
        print(f"⚠️  {total_count - success_count} URLs need attention")

if __name__ == "__main__":
    main()
