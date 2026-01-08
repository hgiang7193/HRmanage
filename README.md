# HR Management System

A comprehensive HR management system built with Flask that includes employee management, project tracking, attendance management, and reporting features.

## Features

- **Authentication & Profile**: Login, password reset, first-time password change
- **Dashboard (Role-based)**: Personal info, leave balance, attendance summary (pie chart), request status, today's check-in/out
- **Employee Management (Admin/HR)**: Employee list with filters, CRUD operations, soft delete (if no project/task), export to Excel
- **Organization Configuration (Admin)**: Department (tree view), rank, job position, work shift management
- **Project Management (Admin/HR/Accounting/PM)**: Project list, CRUD, staff assignment with role/date, removal if no task
- **Role-Based Permissions (Admin)**: Role group management (Admin, Employee, HR, PM), user-role assignment, fine-grained access control (menu/action/data visibility), 403 on unauthorized access
- **Reporting (Role-permitted)**: HR reports (by department/rank/status, leavers), attendance reports (monthly/team, late/absenteeism), project reports (progress, staffing), export to Excel/PDF

## Installation

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Set environment variables (optional):
   - `SECRET_KEY` - your secret key for Flask
   - `DATABASE_URL` - your database URL (defaults to SQLite)
   - `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD` - for email functionality
6. Run the application: `python run.py`

## Usage

1. Access the application at `http://localhost:5000`
2. Login with your credentials
3. Use the navigation menu to access different modules

## Technologies Used

- Flask (Python web framework)
- SQLAlchemy (database ORM)
- Bootstrap (frontend framework)
- Chart.js (data visualization)
- SQLite (default database, can be changed)

## Project Structure

- `app/` - Main application package
  - `auth/` - Authentication module
  - `dashboard/` - Dashboard module
  - `employee/` - Employee management module
  - `organization/` - Organization configuration module
  - `project/` - Project management module
  - `attendance/` - Attendance management module
  - `reports/` - Reporting module
  - `roles/` - Role-based access control module
- `templates/` - HTML templates
- `static/` - Static files (CSS, JS, images)"# HRmanage" 
