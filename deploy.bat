@echo off
REM Production Deployment Script for HR Management System (Windows)

echo 🚀 Starting HR Management System Production Deployment...

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔌 Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo ⬆️ Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo 📥 Installing production dependencies...
pip install -r requirements.txt

REM Create instance folder for database
echo 📁 Creating instance directory...
if not exist "instance" mkdir instance

REM Set environment variables for production
echo ⚙️ Setting up environment variables...
set FLASK_APP=wsgi.py
set FLASK_ENV=production

REM Collect static files
echo 🗃️ Collecting static files...
if not exist "staticfiles" mkdir staticfiles
xcopy /E /Y static staticfiles\ 2>nul || echo No static files to collect...

REM Initialize database with admin account
echo 🌱 Initializing database with admin account...
REM Note: For MySQL, run init_mysql.py instead of init_db.py
REM python init_mysql.py
python init_db.py

echo 💡 For MySQL setup, see MYSQL_SETUP.md for instructions

echo ✅ Deployment completed successfully!
echo.
echo 📊 To run the application in production, use one of the following methods:
echo.
echo    For development/testing: python run.py
echo    With Waitress (Windows): pip install waitress && waitress-serve --host=0.0.0.0 --port=5000 wsgi:application
echo.
echo 🔒 Security note: Ensure SECRET_KEY and database credentials are set as environment variables in production.