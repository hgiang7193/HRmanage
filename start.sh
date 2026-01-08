#!/bin/bash
# Production startup script for HR Management System

# Load environment variables from .env file if it exists
if [ -f .env ]; then
    export $(cat .env | xargs)
fi

# Set default port if not specified
PORT=${PORT:-5000}

echo "🚀 Starting HR Management System on port $PORT..."

# Create instance directory if it doesn't exist
mkdir -p instance

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Set Flask environment
export FLASK_APP=wsgi.py
export FLASK_ENV=production

# Start the application with Gunicorn
if command -v gunicorn >/dev/null 2>&1; then
    echo "🏃 Running with Gunicorn..."
    gunicorn --bind 0.0.0.0:$PORT --workers 3 --timeout 120 --max-requests 1000 --max-requests-jitter 100 wsgi:application
else
    echo "🏃 Running with Flask development server (not recommended for production)..."
    python run.py
fi