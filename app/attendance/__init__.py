from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Attendance, User
from datetime import datetime, date
import calendar

bp = Blueprint('attendance', __name__)

@bp.route('/')
@login_required
def index():
    # Get today's date
    today = date.today()
    
    # Get user's attendance for today
    today_attendance = Attendance.query.filter_by(
        employee_id=current_user.id,
        date=today
    ).first()
    
    # Get user's attendance for the current month
    first_day = today.replace(day=1)
    last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    
    monthly_attendance = Attendance.query.filter(
        Attendance.employee_id == current_user.id,
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).all()
    
    # Calculate attendance stats for the month
    on_time = sum(1 for att in monthly_attendance if att.status == 'on_time')
    late = sum(1 for att in monthly_attendance if att.status == 'late')
    absent = sum(1 for att in monthly_attendance if att.status == 'absent')
    leave = sum(1 for att in monthly_attendance if att.status == 'leave')
    
    return render_template('attendance/index.html',
                           today_attendance=today_attendance,
                           monthly_attendance=monthly_attendance,
                           attendance_stats={
                               'on_time': on_time,
                               'late': late,
                               'absent': absent,
                               'leave': leave,
                               'total': len(monthly_attendance)
                           })

@bp.route('/check-in', methods=['POST'])
@login_required
def check_in():
    today = date.today()
    
    # Check if already checked in today
    existing_attendance = Attendance.query.filter_by(
        employee_id=current_user.id,
        date=today
    ).first()
    
    if existing_attendance:
        if existing_attendance.check_in:
            flash('You have already checked in today', 'error')
            return redirect(url_for('attendance.index'))
        else:
            # Update existing record with check-in time
            existing_attendance.check_in = datetime.now()
            # Determine if late (assuming 9 AM as standard start time)
            standard_start = existing_attendance.check_in.replace(hour=9, minute=0, second=0, microsecond=0)
            if existing_attendance.check_in.time() > standard_start.time():
                existing_attendance.status = 'late'
            else:
                existing_attendance.status = 'on_time'
    else:
        # Create new attendance record
        attendance = Attendance(
            employee_id=current_user.id,
            date=today,
            check_in=datetime.now(),
            status='on_time'  # Will update after comparing with standard start time
        )
        
        # Determine if late
        standard_start = attendance.check_in.replace(hour=9, minute=0, second=0, microsecond=0)
        if attendance.check_in.time() > standard_start.time():
            attendance.status = 'late'
        
        db.session.add(attendance)
    
    db.session.commit()
    flash('Checked in successfully', 'success')
    return redirect(url_for('attendance.index'))

@bp.route('/check-out', methods=['POST'])
@login_required
def check_out():
    today = date.today()
    
    # Find today's attendance record
    attendance = Attendance.query.filter_by(
        employee_id=current_user.id,
        date=today
    ).first()
    
    if not attendance:
        flash('Please check in first', 'error')
        return redirect(url_for('attendance.index'))
    
    if attendance.check_out:
        flash('You have already checked out today', 'error')
        return redirect(url_for('attendance.index'))
    
    # Update check-out time
    attendance.check_out = datetime.now()
    db.session.commit()
    
    flash('Checked out successfully', 'success')
    return redirect(url_for('attendance.index'))

@bp.route('/monthly/<int:year>/<int:month>')
@login_required
def monthly_report(year, month):
    # Validate month and year
    if month < 1 or month > 12:
        flash('Invalid month', 'error')
        return redirect(url_for('attendance.index'))
    
    # Get first and last day of the month
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    
    # Get attendance records for the month
    attendance_records = Attendance.query.filter(
        Attendance.employee_id == current_user.id,
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).order_by(Attendance.date).all()
    
    # Create a dictionary with dates as keys for quick lookup
    attendance_dict = {att.date: att for att in attendance_records}
    
    # Generate all dates in the month
    import calendar
    cal = calendar.monthcalendar(year, month)
    
    # Prepare data for template
    month_days = []
    for week in cal:
        week_days = []
        for day in week:
            if day != 0:  # 0 represents days from previous/next month
                current_date = date(year, month, day)
                attendance = attendance_dict.get(current_date)
                week_days.append({
                    'date': current_date,
                    'attendance': attendance
                })
            else:
                week_days.append({
                    'date': None,
                    'attendance': None
                })
        month_days.append(week_days)
    
    # Calculate monthly stats
    on_time = sum(1 for att in attendance_records if att.status == 'on_time')
    late = sum(1 for att in attendance_records if att.status == 'late')
    absent = sum(1 for att in attendance_records if att.status == 'absent')
    leave = sum(1 for att in attendance_records if att.status == 'leave')
    
    return render_template('attendance/monthly.html',
                           year=year,
                           month=month,
                           month_name=calendar.month_name[month],
                           month_days=month_days,
                           attendance_stats={
                               'on_time': on_time,
                               'late': late,
                               'absent': absent,
                               'leave': leave,
                               'total': len(attendance_records)
                           })

@bp.route('/admin')
@login_required
def admin():
    # Check if user has permission to view attendance admin page
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to view attendance administration', 'error')
        return redirect(url_for('attendance.index'))
    
    # Get all attendance records for the current month
    today = date.today()
    first_day = today.replace(day=1)
    last_day = today.replace(day=calendar.monthrange(today.year, today.month)[1])
    
    attendance_records = Attendance.query.join(Attendance.employee).filter(
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).order_by(Attendance.date.desc(), User.department_id, User.last_name).all()
    
    # Group by date
    from collections import defaultdict
    attendance_by_date = defaultdict(list)
    for record in attendance_records:
        attendance_by_date[record.date].append(record)
    
    return render_template('attendance/admin.html',
                           attendance_by_date=attendance_by_date,
                           current_month=first_day)

@bp.route('/admin/<int:year>/<int:month>')
@login_required
def admin_monthly(year, month):
    # Check if user has permission to view attendance admin page
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to view attendance administration', 'error')
        return redirect(url_for('attendance.index'))
    
    # Validate month and year
    if month < 1 or month > 12:
        flash('Invalid month', 'error')
        return redirect(url_for('attendance.admin'))
    
    # Get first and last day of the month
    first_day = date(year, month, 1)
    last_day = date(year, month, calendar.monthrange(year, month)[1])
    
    # Get attendance records for the month
    attendance_records = Attendance.query.join(Attendance.employee).filter(
        Attendance.date >= first_day,
        Attendance.date <= last_day
    ).order_by(Attendance.date.desc(), User.department_id, User.last_name).all()
    
    # Group by date
    from collections import defaultdict
    attendance_by_date = defaultdict(list)
    for record in attendance_records:
        attendance_by_date[record.date].append(record)
    
    return render_template('attendance/admin.html',
                           attendance_by_date=attendance_by_date,
                           current_month=first_day,
                           selected_month=f"{year}-{month:02d}")

@bp.route('/manual-adjust', methods=['GET', 'POST'])
@login_required
def manual_adjust():
    # Check if user has permission to manually adjust attendance
    if not (current_user.has_role('admin') or current_user.has_role('hr')):
        flash('You do not have permission to manually adjust attendance', 'error')
        return redirect(url_for('attendance.index'))
    
    if request.method == 'POST':
        employee_id = request.form.get('employee_id', type=int)
        attendance_date_str = request.form['date']
        check_in_time = request.form.get('check_in_time')
        check_out_time = request.form.get('check_out_time')
        status = request.form['status']
        notes = request.form.get('notes', '')
        
        # Parse date
        attendance_date = datetime.strptime(attendance_date_str, '%Y-%m-%d').date()
        
        # Find or create attendance record
        attendance = Attendance.query.filter_by(
            employee_id=employee_id,
            date=attendance_date
        ).first()
        
        if attendance:
            # Update existing record
            if check_in_time:
                check_in_datetime = datetime.combine(attendance_date, datetime.strptime(check_in_time, '%H:%M').time())
                attendance.check_in = check_in_datetime
            else:
                attendance.check_in = None
                
            if check_out_time:
                check_out_datetime = datetime.combine(attendance_date, datetime.strptime(check_out_time, '%H:%M').time())
                attendance.check_out = check_out_datetime
            else:
                attendance.check_out = None
                
            attendance.status = status
        else:
            # Create new record
            attendance = Attendance(
                employee_id=employee_id,
                date=attendance_date,
                status=status
            )
            
            if check_in_time:
                check_in_datetime = datetime.combine(attendance_date, datetime.strptime(check_in_time, '%H:%M').time())
                attendance.check_in = check_in_datetime
                
            if check_out_time:
                check_out_datetime = datetime.combine(attendance_date, datetime.strptime(check_out_time, '%H:%M').time())
                attendance.check_out = check_out_datetime
            
            db.session.add(attendance)
        
        db.session.commit()
        flash('Attendance record updated successfully', 'success')
        return redirect(url_for('attendance.admin'))
    
    # Get employees for dropdown
    employees = User.query.all()
    
    return render_template('attendance/manual_adjust.html', employees=employees)