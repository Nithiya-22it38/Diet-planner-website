"""
Diet Planner Web Application - Main Entry Point
A full-featured personalized nutrition tracking and meal planning application.
Built with Flask, MySQL, and modern web technologies.
"""
import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file BEFORE anything else
load_dotenv()

from app import create_app
from config.config import get_config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = create_app(os.environ.get('FLASK_ENV', 'development'))

if __name__ == '__main__':
    logger.info("Starting Diet Planner Application...")
    app.run(
        host='0.0.0.0',
        port=int(os.environ.get('PORT', 5000)),
        debug=app.config['DEBUG']
    )
