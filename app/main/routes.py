"""Main blueprint for home, dashboard, and calorie calculator."""
from flask import Blueprint, render_template, request, flash, session, redirect, url_for, current_app
from app.database import execute_query
from app.auth.routes import login_required
from app.external_api import fetch_external_food_items
from datetime import datetime, timedelta, date
import logging

logger = logging.getLogger(__name__)
main_bp = Blueprint('main', __name__)


def calculate_calorie_needs(age, weight, height, gender, activity_level, goal):
    """
    Calculate daily calorie needs using Mifflin-St Jeor formula.
    
    Args:
        age (int): User age in years
        weight (float): Weight in kg
        height (float): Height in cm
        gender (str): 'male' or 'female'
        activity_level (str): Activity level multiplier
        goal (str): 'lose', 'maintain', or 'gain'
    
    Returns:
        int: Daily calorie requirement
    """
    # BMR calculation using Mifflin-St Jeor formula
    if gender.lower() == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    
    # Activity factors
    activity_factors = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }
    
    tdee = bmr * activity_factors.get(activity_level, 1.55)
    
    # Adjust for goal
    if goal == 'lose':
        tdee -= 500  # 500 calorie deficit for ~0.5kg loss per week
    elif goal == 'gain':
        tdee += 500  # 500 calorie surplus for ~0.5kg gain per week
    
    return int(tdee)


@main_bp.route('/')
def index():
    """Home page."""
    user_id = session.get('user_id')
    context = {
        'is_authenticated': user_id is not None,
        'page_title': 'Diet Planner - Your Personal Nutrition Coach'
    }
    return render_template('index.html', **context)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard with daily summary and statistics."""
    user_id = session['user_id']
    today = datetime.now().date()
    
    try:
        # Get user profile
        user_query = """
            SELECT id, username, email, age, gender, height_cm, weight_kg, 
                   activity_level, goal, daily_calorie_goal
            FROM users WHERE id = %s
        """
        user = execute_query(current_app, user_query, (user_id,), fetch_one=True, fetch_all=False)
        
        if not user:
            logger.error(f"User {user_id} not found")
            flash('User profile not found.', 'danger')
            return redirect(url_for('main.index'))
        
        # Get today's meals
        meals_query = """
            SELECT m.id, m.meal_type, f.name, f.calories, f.carbs_g, f.protein_g, f.fats_g, m.quantity
            FROM meals m
            JOIN food_items f ON m.food_id = f.id
            WHERE m.user_id = %s AND m.meal_date = %s
            ORDER BY m.meal_type
        """
        meals = execute_query(current_app, meals_query, (user_id, today), fetch_all=True)
        
        # Handle case where meals query might fail due to missing food items
        if meals is None:
            meals = []
        
        # Calculate totals
        totals = {
            'calories': 0,
            'protein': 0,
            'carbs': 0,
            'fats': 0,
            'meals_count': len(meals)
        }
        
        for meal in meals:
            quantity = meal['quantity'] or 1.0
            totals['calories'] += int(meal['calories'] * quantity)
            totals['protein'] += float(meal['protein_g'] * quantity)
            totals['carbs'] += float(meal['carbs_g'] * quantity)
            totals['fats'] += float(meal['fats_g'] * quantity)
        
        # Get progress history (last 7 days) - fallback to meal data if progress empty
        progress_history = []
        try:
            progress_query = """
                SELECT progress_date, weight_kg, total_calories, exercise_minutes
                FROM daily_progress
                WHERE user_id = %s AND progress_date >= DATE_SUB(%s, INTERVAL 6 DAY)
                ORDER BY progress_date DESC
            """
            progress_history = execute_query(current_app, progress_query, (user_id, today), fetch_all=True) or []
            
            # If no progress history, build from meal data
            if not progress_history:
                meal_progress_query = """
                    SELECT DATE(m.meal_date) as progress_date, SUM(m.calories_consumed) as total_calories
                    FROM meals m
                    WHERE m.user_id = %s AND m.meal_date >= DATE_SUB(%s, INTERVAL 6 DAY)
                    GROUP BY DATE(m.meal_date)
                    ORDER BY m.meal_date DESC
                """
                progress_history = execute_query(current_app, meal_progress_query, (user_id, today), fetch_all=True) or []
        except Exception as progress_error:
            logger.warning(f"Could not load progress history: {progress_error}")
            progress_history = []
        
        for entry in progress_history:
            if isinstance(entry.get('progress_date'), date):
                entry['progress_date'] = entry['progress_date'].isoformat()
        
        # Group meals by type
        meals_by_type = {}
        for meal in meals:
            meal_type = meal['meal_type'].capitalize()
            if meal_type not in meals_by_type:
                meals_by_type[meal_type] = []
            meals_by_type[meal_type].append(meal)
        
        # Calculate remaining calories
        calorie_goal = user.get('daily_calorie_goal') or 2000
        
        # Try to calculate personalized goal if user data is complete
        if not user.get('daily_calorie_goal'):
            try:
                if all([user.get('age'), user.get('weight_kg'), user.get('height_cm'), 
                       user.get('gender'), user.get('activity_level'), user.get('goal')]):
                    calorie_goal = calculate_calorie_needs(
                        user['age'], user['weight_kg'], user['height_cm'],
                        user['gender'], user['activity_level'], user['goal']
                    )
            except Exception as calc_error:
                logger.warning(f"Could not calculate personalized calorie goal: {calc_error}")
                calorie_goal = 2000
        
        remaining_calories = calorie_goal - totals['calories']
        
        context = {
            'user': user,
            'meals': meals,
            'meals_by_type': meals_by_type,
            'totals': totals,
            'calorie_goal': calorie_goal,
            'remaining_calories': remaining_calories,
            'calories_percentage': (totals['calories'] / calorie_goal * 100) if calorie_goal > 0 else 0,
            'progress_history': progress_history,
            'today': today
        }
        
        return render_template('dashboard.html', **context)
    
    except Exception as e:
        logger.error(f"Dashboard error for user {user_id}: {e}")
        flash('Error loading dashboard', 'danger')
        return redirect(url_for('main.index'))


@main_bp.route('/calculator', methods=['GET', 'POST'])
def calculator():
    """Calorie calculator for determining daily calorie needs."""
    result = None
    
    if request.method == 'POST':
        try:
            age = int(request.form.get('age'))
            weight = float(request.form.get('weight'))
            height = float(request.form.get('height'))
            gender = request.form.get('gender')
            activity_level = request.form.get('activity_level')
            goal = request.form.get('goal')
            
            # Validate inputs
            if not all([age, weight, height, gender, activity_level, goal]):
                flash('All fields are required.', 'danger')
                return redirect(url_for('main.calculator'))
            
            if age < 10 or age > 120:
                flash('Please enter a valid age between 10 and 120.', 'danger')
                return redirect(url_for('main.calculator'))
            
            if weight < 30 or weight > 300:
                flash('Please enter a valid weight between 30 and 300 kg.', 'danger')
                return redirect(url_for('main.calculator'))
            
            if height < 100 or height > 250:
                flash('Please enter a valid height between 100 and 250 cm.', 'danger')
                return redirect(url_for('main.calculator'))
            
            # Calculate calorie needs
            daily_calories = calculate_calorie_needs(age, weight, height, gender, activity_level, goal)
            bmr = int(10 * weight + 6.25 * height - 5 * age + 5 if gender == 'male'
                      else 10 * weight + 6.25 * height - 5 * age - 161)
            
            # Save to user profile if logged in
            if session.get('user_id'):
                user_id = session['user_id']
                update_query = """
                    UPDATE users
                    SET age = %s, weight_kg = %s, height_cm = %s, gender = %s,
                        activity_level = %s, goal = %s, daily_calorie_goal = %s
                    WHERE id = %s
                """
                execute_query(current_app, update_query, 
                            (age, weight, height, gender, activity_level, goal, daily_calories, user_id),
                            fetch_all=False)
            
            result = {
                'daily_calories': round(daily_calories),
                'bmr': round(bmr),
                'protein_g': round(daily_calories * 0.30 / 4),
                'carbs_g': round(daily_calories * 0.50 / 4),
                'fats_g': round(daily_calories * 0.20 / 9)
            }
            
            flash('Calorie calculation completed!', 'success')
        
        except ValueError:
            flash('Please enter valid numbers for all fields.', 'danger')
        except Exception as e:
            logger.error(f"Calculator error: {e}")
            flash('An error occurred in the calculator.', 'danger')
    
    context = {
        'result': result,
        'page_title': 'Calorie Calculator'
    }
    return render_template('calculator.html', **context)


@main_bp.route('/profile')
@login_required
def profile():
    """User profile page."""
    user_id = session['user_id']
    
    try:
        query = "SELECT * FROM users WHERE id = %s"
        user = execute_query(current_app, query, (user_id,), fetch_one=True, fetch_all=False)
        
        return render_template('profile.html', user=user, page_title='Profile')
    except Exception as e:
        logger.error(f"Profile error: {e}")
        flash('Error loading profile', 'danger')
        return redirect(url_for('main.dashboard'))


@main_bp.route('/progress', methods=['GET', 'POST'])
@login_required
def progress():
    """Track daily progress metrics."""
    user_id = session['user_id']
    today = datetime.now().date()
    progress_history = []

    if request.method == 'POST':
        try:
            progress_date = request.form.get('progress_date', str(today))
            weight = float(request.form.get('weight', 0) or 0)
            total_calories = int(request.form.get('total_calories', 0) or 0)
            water_intake_ml = int(request.form.get('water_intake_ml', 0) or 0)
            exercise_minutes = int(request.form.get('exercise_minutes', 0) or 0)
            notes = request.form.get('notes', '').strip()

            if weight <= 0 or total_calories < 0:
                flash('Please provide valid weight and calories.', 'danger')
                return redirect(url_for('main.progress'))

            progress_query = """
                INSERT INTO daily_progress
                (user_id, progress_date, weight_kg, total_calories, water_intake_ml, exercise_minutes, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    weight_kg = VALUES(weight_kg),
                    total_calories = VALUES(total_calories),
                    water_intake_ml = VALUES(water_intake_ml),
                    exercise_minutes = VALUES(exercise_minutes),
                    notes = VALUES(notes)
            """
            execute_query(current_app, progress_query,
                          (user_id, progress_date, weight, total_calories, water_intake_ml, exercise_minutes, notes),
                          fetch_all=False)
            flash('Progress saved successfully!', 'success')
            return redirect(url_for('main.progress'))
        except ValueError:
            flash('Please enter valid numbers for progress values.', 'danger')
        except Exception as e:
            logger.error(f"Progress update error: {e}")
            flash('Could not save progress. Please try again.', 'danger')
    try:
        progress_query = """
            SELECT progress_date, weight_kg, total_calories, water_intake_ml,
                   exercise_minutes, notes
            FROM daily_progress
            WHERE user_id = %s
            ORDER BY progress_date DESC
            LIMIT 14
        """
        progress_history = execute_query(current_app, progress_query, (user_id,), fetch_all=True)
    except Exception as e:
        logger.error(f"Error loading progress page: {e}")
        flash('Error loading progress tracker', 'danger')

    return render_template('progress.html', progress_history=progress_history, page_title='Progress Tracker', today=today)


@main_bp.route('/food-database')
def food_database():
    """Browse food database."""
    category = request.args.get('category')
    search = request.args.get('search', '')
    source = request.args.get('source', 'local').lower()
    external_search = source == 'external' or request.args.get('external', 'false').lower() in ('1', 'true', 'yes')
    
    try:
        if external_search:
            if search:
                foods = fetch_external_food_items(search)
            else:
                foods = []
                flash('Enter a search term to query the external food database.', 'warning')
            categories = []
        elif search:
            query = """
                SELECT * FROM food_items
                WHERE name LIKE %s OR description LIKE %s
                ORDER BY name
            """
            search_term = f"%{search}%"
            foods = execute_query(current_app, query, (search_term, search_term), fetch_all=True)
            category_query = "SELECT DISTINCT category FROM food_items ORDER BY category"
            categories = execute_query(current_app, category_query, fetch_all=True)
        elif category:
            query = """
                SELECT * FROM food_items
                WHERE category = %s
                ORDER BY name
            """
            foods = execute_query(current_app, query, (category,), fetch_all=True)
            category_query = "SELECT DISTINCT category FROM food_items ORDER BY category"
            categories = execute_query(current_app, category_query, fetch_all=True)
        else:
            query = "SELECT * FROM food_items ORDER BY category, name"
            foods = execute_query(current_app, query, fetch_all=True)
            category_query = "SELECT DISTINCT category FROM food_items ORDER BY category"
            categories = execute_query(current_app, category_query, fetch_all=True)
        
        context = {
            'foods': foods,
            'categories': categories,
            'selected_category': category,
            'search_query': search,
            'page_title': 'Food Database',
            'external_search': external_search
        }
        return render_template('food_database.html', **context)
    
    except Exception as e:
        logger.error(f"Food database error: {e}")
        flash('Error loading food database', 'danger')
        return redirect(url_for('main.index'))
