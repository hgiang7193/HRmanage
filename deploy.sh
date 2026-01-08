#!/bin/bash
# Production Deployment Script for HR Management System

set -e  # Exit immediately if a command exits with a non-zero status

echo "🚀 Starting HR Management System Production Deployment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing production dependencies..."
pip install -r requirements.txt

# Create instance folder for database
echo "📁 Creating instance directory..."
mkdir -p instance

# Set environment variables for production
echo "⚙️ Setting up environment variables..."
export FLASK_APP=wsgi.py
export FLASK_ENV=production

# Run database migrations (if any exist)
if [ -f "migrate.py" ] || [ -d "migrations" ]; then
    echo "🔄 Running database migrations..."
    flask db upgrade
else
    echo "ℹ️ No migrations found, skipping database migration..."
fi

# Collect static files (if using a CDN or static file server)
echo "🗃️ Collecting static files..."
mkdir -p staticfiles
cp -r static/* staticfiles/ 2>/dev/null || echo "No static files to collect..."

# Initialize database with admin account
echo "🌱 Initializing database with admin account..."
# Note: For MySQL, run init_mysql.py instead of init_db.py
# python init_mysql.py
python init_db.py

echo "💡 For MySQL setup, see MYSQL_SETUP.md for instructions"

echo "✅ Deployment completed successfully!"
echo ""
echo "📊 To run the application in production, use one of the following methods:"
echo ""
echo "   For development/testing: python run.py"
echo "   With Gunicorn: gunicorn wsgi:application -b 0.0.0.0:5000"
echo "   With Waitress (Windows): pip install waitress && waitress-serve --host=0.0.0.0 --port=5000 wsgi:application"
echo ""
echo "🔒 Security note: Ensure SECRET_KEY and database credentials are set as environment variables in production."