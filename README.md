# HRMS - Human Resource Management System

A comprehensive Django-based Human Resource Management System designed for companies with 400-500 employees across multiple locations.

## Features

### Core Modules
- **User Management & Authentication** - Role-based access control with multiple privilege levels
- **Employee Management** - Complete employee lifecycle management
- **Attendance Management** - Time tracking, shift management, and attendance monitoring
- **Leave Management** - Leave applications, approvals, and balance tracking
- **Payroll Management** - Salary processing, slip generation, and tax calculations
- **Recruitment Management** - Job postings, candidate tracking, and onboarding

### Key Capabilities
- **Multi-location Support** - Manage employees across different office locations
- **Role-based Dashboards** - Customized dashboards for different user roles
- **Privilege Level Access** - Super Admin, HR Admin, HR Manager, Team Lead, Employee roles
- **Comprehensive Reporting** - Analytics and reports for all modules
- **Mobile Responsive** - Works seamlessly on desktop and mobile devices
- **API Support** - RESTful APIs for integration with other systems

## System Requirements

- Python 3.8+
- PostgreSQL 12+
- Redis (for caching and background tasks)
- Node.js (for frontend assets, optional)

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd hrms_project
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DB_NAME=hrms_db
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432
REDIS_URL=redis://localhost:6379/0
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-email-password
```

### 5. Database Setup
```bash
# Create PostgreSQL database
createdb hrms_db

# Run migrations
python manage.py makemigrations
python manage.py migrate
```

### 6. Load Initial Data
```bash
# Setup initial data (locations, departments, leave types, etc.)
python manage.py setup_initial_data --create-superuser
```

### 7. Create Static Files
```bash
python manage.py collectstatic
```

### 8. Run Development Server
```bash
python manage.py runserver
```

The application will be available at `http://localhost:8000`

## Default Login Credentials

After running the initial data setup:
- **Username:** admin
- **Password:** admin123

## Project Structure

```
hrms_project/
├── accounts/              # User management and authentication
├── attendance/            # Attendance tracking and management
├── core/                  # Common models and utilities
├── dashboard/             # Dashboard views and templates
├── employees/             # Employee management
├── leave_management/      # Leave applications and approvals
├── payroll/              # Salary processing and payslips
├── recruitment/          # Job postings and candidate management
├── templates/            # HTML templates
├── static/               # Static files (CSS, JS, images)
├── media/                # User uploaded files
├── hrms/                 # Main project settings
├── requirements.txt      # Python dependencies
└── manage.py            # Django management script
```

## User Roles and Permissions

### Super Admin
- Full system access
- Multi-location oversight
- System configuration
- User role management

### HR Admin
- Employee data management
- Leave and attendance oversight
- Salary processing
- Recruitment management

### HR Manager
- Department-wise employee management
- Leave approval workflows
- Performance tracking
- Reporting capabilities

### Team Lead/Manager
- Team member management
- Leave approvals for direct reports
- Team attendance monitoring
- Basic reporting

### Employee
- Personal profile management
- Leave applications
- Attendance viewing
- Salary slip access

## Key Features by Module

### Employee Management
- Complete employee profiles
- Document management
- Asset tracking
- Emergency contacts
- Skills and education tracking

### Attendance Management
- Multiple check-in methods (biometric, RFID, mobile app)
- Flexible work schedules
- Overtime tracking
- Attendance regularization
- Real-time monitoring

### Leave Management
- Multiple leave types
- Configurable leave policies
- Multi-level approval workflows
- Leave balance tracking
- Calendar integration

### Payroll Management
- Flexible salary structures
- Automated calculations
- Tax computations
- Salary slip generation
- Loan and advance management

### Recruitment Management
- Job requisition workflow
- Multi-channel job posting
- Candidate tracking
- Interview scheduling
- Onboarding checklists

## API Documentation

The system provides RESTful APIs for all major functionalities. API documentation is available at `/api/docs/` when the server is running.

## Deployment

### Production Setup
1. Set `DEBUG=False` in environment variables
2. Configure proper database settings
3. Set up Redis for production
4. Configure email settings
5. Set up SSL certificates
6. Use a production WSGI server (Gunicorn)
7. Set up reverse proxy (Nginx)

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up -d
```

## Background Tasks

The system uses Celery for background tasks:
```bash
# Start Celery worker
celery -A hrms worker -l info

# Start Celery beat (for scheduled tasks)
celery -A hrms beat -l info
```

## Testing

Run the test suite:
```bash
python manage.py test
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Changelog

### Version 1.0.0
- Initial release
- Core HRMS functionality
- Multi-location support
- Role-based access control
- Complete employee lifecycle management

## Roadmap

### Upcoming Features
- Mobile application
- Advanced analytics and reporting
- Integration with third-party systems
- Performance management module
- Training and development tracking
- Asset management enhancement
- Advanced workflow automation

## Technical Specifications

### Database Schema
- PostgreSQL with optimized indexes
- Foreign key relationships for data integrity
- Audit trails for all critical operations
- Soft deletes for data retention

### Security Features
- Role-based access control
- Session management
- CSRF protection
- SQL injection prevention
- XSS protection
- Secure file uploads

### Performance Optimizations
- Database query optimization
- Caching with Redis
- Lazy loading for large datasets
- Pagination for list views
- Background task processing

### Scalability
- Horizontal scaling support
- Load balancer compatible
- Microservices ready architecture
- API-first design
- Cloud deployment ready
