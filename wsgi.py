"""
WSGI entry point for production deployment.
Use this with Gunicorn or other WSGI servers.
Example: gunicorn wsgi:app
"""
import os
from app import create_app

# Create app using factory
app = create_app(os.environ.get('FLASK_ENV', 'production'))

if __name__ == "__main__":
    app.run()
