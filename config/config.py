"""
Configuration management for Diet Planner application.
Supports development, testing, and production environments.
"""
import os
from datetime import timedelta


class Config:
    """Base configuration with common settings."""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    
    # Database
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'diet_planner')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', '3306'))
    
    # Application settings
    ITEMS_PER_PAGE = 10
    MAX_UPLOAD_SIZE = 16 * 1024 * 1024  # 16MB


class DevelopmentConfig(Config):
    """Development environment configuration."""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False


class ProductionConfig(Config):
    """Production environment configuration."""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    """Testing environment configuration."""
    TESTING = True
    MYSQL_DB = 'diet_planner_test'
    WTF_CSRF_ENABLED = False


def get_config(environment='development'):
    """Get configuration object based on environment."""
    config_map = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    return config_map.get(environment, DevelopmentConfig)
