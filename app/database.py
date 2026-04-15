"""
Database initialization and connection management for MySQL.
Handles schema creation and utility functions.
"""
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def get_db_connection(app):
    """
    Get MySQL database connection using Flask configuration.
    
    Args:
        app (Flask): Flask application instance
    
    Returns:
        mysql.connector.connection.MySQLConnection: Database connection
    """
    try:
        conn = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB'],
            port=app.config['MYSQL_PORT'],
            charset='utf8mb4',
            autocommit=True
        )
        return conn
    except Error as e:
        logger.error(f"Database connection error: {e}")
        raise


def init_db(app):
    """
    Initialize the database with required tables.
    
    Args:
        app (Flask): Flask application instance
    """
    try:
        conn = mysql.connector.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            port=app.config['MYSQL_PORT']
        )
        cursor = conn.cursor()
        
        # Create database if not exists
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {app.config['MYSQL_DB']}")
        conn.database = app.config['MYSQL_DB']
        
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT PRIMARY KEY AUTO_INCREMENT,
                email VARCHAR(255) UNIQUE NOT NULL,
                username VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(255),
                age INT,
                gender ENUM('male', 'female', 'other'),
                height_cm DECIMAL(5,2),
                weight_kg DECIMAL(5,2),
                activity_level ENUM('sedentary', 'light', 'moderate', 'active', 'very_active') DEFAULT 'moderate',
                goal ENUM('lose', 'maintain', 'gain') DEFAULT 'maintain',
                daily_calorie_goal INT,
                profile_picture_url VARCHAR(255),
                bio TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT TRUE,
                INDEX idx_email (email),
                INDEX idx_username (username)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS food_items (
                id INT PRIMARY KEY AUTO_INCREMENT,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                calories INT NOT NULL,
                carbs_g DECIMAL(6,2) NOT NULL,
                protein_g DECIMAL(6,2) NOT NULL,
                fats_g DECIMAL(6,2) NOT NULL,
                fiber_g DECIMAL(6,2),
                sodium_mg INT,
                category VARCHAR(100),
                serving_size VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_category (category),
                INDEX idx_name (name)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meals (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                food_id INT NOT NULL,
                meal_type ENUM('breakfast', 'lunch', 'dinner', 'snack') NOT NULL,
                quantity DECIMAL(5,2) DEFAULT 1.0,
                meal_date DATE NOT NULL,
                calories_consumed INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (food_id) REFERENCES food_items(id) ON DELETE CASCADE,
                INDEX idx_user_date (user_id, meal_date),
                INDEX idx_meal_type (meal_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_progress (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                progress_date DATE NOT NULL,
                weight_kg DECIMAL(5,2),
                total_calories INT DEFAULT 0,
                total_protein_g DECIMAL(6,2) DEFAULT 0,
                total_carbs_g DECIMAL(6,2) DEFAULT 0,
                total_fats_g DECIMAL(6,2) DEFAULT 0,
                water_intake_ml INT DEFAULT 0,
                exercise_minutes INT DEFAULT 0,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE KEY unique_user_date (user_id, progress_date),
                INDEX idx_user_date (user_id, progress_date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recipes (
                id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT NOT NULL,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                instructions TEXT,
                prep_time_minutes INT,
                cook_time_minutes INT,
                servings INT DEFAULT 1,
                total_calories INT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                INDEX idx_user_id (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """)
        
        # Insert default food items if table is empty
        cursor.execute("SELECT COUNT(*) FROM food_items")
        if cursor.fetchone()[0] == 0:
            default_foods = [
                ('Apple', 'Fresh red apple', 52, 14, 0.3, 0.2, 2.4, 2, 'Fruits', '100g'),
                ('Boiled Egg', 'Protein-rich egg', 68, 1, 6, 5, 0, 370, 'Protein', '1 egg'),
                ('Brown Rice', 'Whole grain brown rice', 111, 23, 2.6, 0.9, 1.8, 7, 'Grains', '100g'),
                ('Oatmeal', 'Rolled oats', 150, 27, 5, 2.5, 4, 1, 'Grains', '100g'),
                ('Banana', 'Medium yellow banana', 90, 23, 1, 0.3, 2.7, 1, 'Fruits', '100g'),
                ('Grilled Chicken Breast', 'Lean protein source', 220, 0, 40, 5, 0, 74, 'Protein', '100g'),
                ('Mixed Salad', 'Fresh vegetables', 80, 16, 2, 0.5, 3.5, 50, 'Vegetables', '200g'),
                ('Steamed Broccoli', 'Nutrient-dense vegetable', 34, 7, 3, 0.4, 2.4, 66, 'Vegetables', '100g'),
                ('Sweet Potato', 'High in vitamins', 86, 20, 1.6, 0.1, 3, 55, 'Vegetables', '100g'),
                ('Salmon', 'Omega-3 rich fish', 206, 0, 22, 13, 0, 75, 'Protein', '100g'),
                ('Almond Butter', 'Protein and healthy fats', 588, 21, 21, 52, 3.5, 190, 'Dairy', '2 tbsp'),
                ('Greek Yogurt', 'High protein dairy', 59, 3.3, 10.2, 0.4, 0, 75, 'Dairy', '100g'),
            ]
            for food in default_foods:
                cursor.execute("""
                    INSERT INTO food_items 
                    (name, description, calories, carbs_g, protein_g, fats_g, fiber_g, sodium_mg, category, serving_size)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, food)
        
        conn.commit()
        cursor.close()
        conn.close()
        logger.info("Database initialized successfully")
        
    except Error as e:
        logger.error(f"Database initialization error: {e}")
        raise


def execute_query(app, query, params=None, fetch_one=False, fetch_all=True, return_lastrowid=False):
    """
    Execute a database query.
    
    Args:
        app (Flask): Flask application instance
        query (str): SQL query string
        params (tuple): Query parameters
        fetch_one (bool): Fetch only one result
        fetch_all (bool): Fetch all results
        return_lastrowid (bool): Return the auto-generated last inserted id
    
    Returns:
        list or dict or None: Query results
    """
    try:
        conn = get_db_connection(app)
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        
        if fetch_one:
            result = cursor.fetchone()
        elif return_lastrowid:
            result = cursor.lastrowid
        elif fetch_all:
            result = cursor.fetchall()
        else:
            result = cursor.rowcount
        
        cursor.close()
        conn.close()
        return result
    except Error as e:
        logger.error(f"Query execution error: {e}")
        raise
