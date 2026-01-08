import os
from app import create_app
from app.models import db

try:
    app = create_app(os.environ.get('FLASK_CONFIG', 'default'))
except Exception as e:
    print(f"❌ Error creating app: {e}")
    print("💡 Make sure your database server is running and credentials are correct.")
    print("💡 Check config.py for database configuration.")
    exit(1)

@app.shell_context_processor
def make_shell_context():
    return {'db': db}

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))