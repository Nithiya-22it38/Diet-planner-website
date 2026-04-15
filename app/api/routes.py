"""RESTful API blueprint for meal tracking and user data."""
from flask import Blueprint, request, jsonify, session, current_app
from app.database import execute_query
from app.auth.routes import login_required
from app.external_api import fetch_external_food_items
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)
api_bp = Blueprint('api', __name__)


@api_bp.before_request
def check_authentication():
    """Check if user is authenticated for API requests."""
    if not session.get('user_id'):
        return jsonify({'error': 'Unauthorized'}), 401


@api_bp.route('/meals/today', methods=['GET'])
def get_today_meals():
    """Get all meals for today."""
    try:
        user_id = session['user_id']
        today = date.today()
        
        query = """
            SELECT m.id, m.meal_type, f.name, f.calories, f.carbs_g, f.protein_g, f.fats_g, m.quantity
            FROM meals m
            JOIN food_items f ON m.food_id = f.id
            WHERE m.user_id = %s AND m.meal_date = %s
            ORDER BY m.meal_type
        """
        meals = execute_query(current_app, query, (user_id, today), fetch_all=True)
        
        # Calculate totals
        totals = {'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0}
        for meal in meals:
            quantity = meal['quantity'] or 1.0
            totals['calories'] += int(meal['calories'] * quantity)
            totals['protein'] += float(meal['protein_g'] * quantity)
            totals['carbs'] += float(meal['carbs_g'] * quantity)
            totals['fats'] += float(meal['fats_g'] * quantity)
        
        return jsonify({
            'success': True,
            'meals': meals,
            'totals': totals,
            'meal_count': len(meals)
        })
    
    except Exception as e:
        logger.error(f"Error fetching today's meals: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/meals/date/<date_str>', methods=['GET'])
def get_meals_by_date(date_str):
    """Get meals for a specific date."""
    try:
        user_id = session['user_id']
        
        query = """
            SELECT m.id, m.meal_type, f.name, f.calories, f.carbs_g, f.protein_g, f.fats_g, m.quantity
            FROM meals m
            JOIN food_items f ON m.food_id = f.id
            WHERE m.user_id = %s AND m.meal_date = %s
            ORDER BY m.meal_type
        """
        meals = execute_query(current_app, query, (user_id, date_str), fetch_all=True)
        
        # Calculate totals
        totals = {'calories': 0, 'protein': 0, 'carbs': 0, 'fats': 0}
        for meal in meals:
            quantity = meal['quantity'] or 1.0
            totals['calories'] += int(meal['calories'] * quantity)
            totals['protein'] += float(meal['protein_g'] * quantity)
            totals['carbs'] += float(meal['carbs_g'] * quantity)
            totals['fats'] += float(meal['fats_g'] * quantity)
        
        return jsonify({
            'success': True,
            'date': date_str,
            'meals': meals,
            'totals': totals
        })
    
    except Exception as e:
        logger.error(f"Error fetching meals by date: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/stats/summary', methods=['GET'])
def get_stats_summary():
    """Get user statistics summary."""
    try:
        user_id = session['user_id']
        
        # Weekly average
        weekly_query = """
            SELECT AVG(total_calories) as avg_calories, 
                   MAX(total_calories) as max_calories,
                   MIN(total_calories) as min_calories,
                   COUNT(*) as days_logged
            FROM daily_progress
            WHERE user_id = %s AND progress_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        """
        weekly_stats = execute_query(current_app, weekly_query, (user_id,), 
                                     fetch_one=True, fetch_all=False)
        
        # Monthly average
        monthly_query = """
            SELECT AVG(total_calories) as avg_calories,
                   COUNT(*) as days_logged
            FROM daily_progress
            WHERE user_id = %s AND progress_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        """
        monthly_stats = execute_query(current_app, monthly_query, (user_id,), 
                                      fetch_one=True, fetch_all=False)
        
        return jsonify({
            'success': True,
            'weekly': weekly_stats,
            'monthly': monthly_stats
        })
    
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/foods/search', methods=['GET'])
def search_foods():
    """Search food items with basic info."""
    try:
        query_text = request.args.get('q', '').strip()
        category = request.args.get('category')
        
        if not query_text and not category:
            return jsonify({'success': False, 'error': 'Query or category required'}), 400
        
        if query_text:
            query = """
                SELECT id, name, calories, category FROM food_items
                WHERE name LIKE %s OR description LIKE %s
                ORDER BY name
                LIMIT 20
            """
            search_term = f"%{query_text}%"
            foods = execute_query(current_app, query, (search_term, search_term), fetch_all=True)
        else:
            query = """
                SELECT id, name, calories, category FROM food_items
                WHERE category = %s
                ORDER BY name
                LIMIT 20
            """
            foods = execute_query(current_app, query, (category,), fetch_all=True)
        
        return jsonify({
            'success': True,
            'foods': foods,
            'count': len(foods)
        })
    
    except Exception as e:
        logger.error(f"Error searching foods: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/foods/search/detailed', methods=['GET'])
def search_foods_detailed():
    """Search food items with complete nutrition details."""
    try:
        query_text = request.args.get('q', '').strip()
        category = request.args.get('category')
        
        if not query_text and not category:
            return jsonify({'success': False, 'error': 'Query or category required'}), 400
        
        if query_text:
            query = """
                SELECT id, name, calories, protein_g, carbs_g, fats_g, fiber_g, 
                       sugar_g, sodium_mg, category, serving_size, description
                FROM food_items
                WHERE name LIKE %s OR description LIKE %s
                ORDER BY name
                LIMIT 50
            """
            search_term = f"%{query_text}%"
            foods = execute_query(current_app, query, (search_term, search_term), fetch_all=True)
        else:
            query = """
                SELECT id, name, calories, protein_g, carbs_g, fats_g, fiber_g,
                       sugar_g, sodium_mg, category, serving_size, description
                FROM food_items
                WHERE category = %s
                ORDER BY name
                LIMIT 50
            """
            foods = execute_query(current_app, query, (category,), fetch_all=True)
        
        return jsonify({
            'success': True,
            'foods': foods,
            'count': len(foods)
        })
    
    except Exception as e:
        logger.error(f"Error searching foods detailed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/foods/external', methods=['GET'])
def external_food_search():
    """Search the external food API and return nutrition details."""
    try:
        query_text = request.args.get('q', '').strip()
        if not query_text:
            return jsonify({'success': False, 'error': 'Query required'}), 400

        foods = fetch_external_food_items(query_text, page_size=50)
        return jsonify({
            'success': True,
            'foods': foods,
            'count': len(foods)
        })
    except Exception as e:
        logger.error(f"Error searching external food API: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/user/profile', methods=['GET'])
def get_user_profile():
    """Get user profile information."""
    try:
        user_id = session['user_id']
        
        query = """
            SELECT id, email, username, full_name, age, gender, height_cm, weight_kg,
                   activity_level, goal, daily_calorie_goal
            FROM users
            WHERE id = %s
        """
        user = execute_query(current_app, query, (user_id,), fetch_one=True, fetch_all=False)
        
        if not user:
            return jsonify({'success': False, 'error': 'User not found'}), 404
        
        return jsonify({
            'success': True,
            'user': user
        })
    
    except Exception as e:
        logger.error(f"Error fetching user profile: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@api_bp.route('/user/profile', methods=['PUT'])
def update_user_profile():
    """Update user profile information."""
    try:
        user_id = session['user_id']
        data = request.get_json()
        
        allowed_fields = ['full_name', 'age', 'gender', 'height_cm', 'weight_kg', 
                         'activity_level', 'goal', 'daily_calorie_goal']
        
        updates = []
        values = []
        
        for field in allowed_fields:
            if field in data:
                updates.append(f"{field} = %s")
                values.append(data[field])
        
        if not updates:
            return jsonify({'success': False, 'error': 'No fields to update'}), 400
        
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)} WHERE id = %s"
        execute_query(current_app, query, values, fetch_all=False)
        
        return jsonify({'success': True, 'message': 'Profile updated'})
    
    except Exception as e:
        logger.error(f"Error updating user profile: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
