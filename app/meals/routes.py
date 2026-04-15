"""Meals blueprint for meal tracking and management."""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app, jsonify
from app.database import execute_query
from app.auth.routes import login_required
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)
meals_bp = Blueprint('meals', __name__)


@meals_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_meal():
    """Add a meal for the user."""
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            food_id = request.form.get('food_id')
            external_item = request.form.get('external_item') == '1'
            meal_type = request.form.get('meal_type')
            quantity = float(request.form.get('quantity', 1.0))
            meal_date = request.form.get('meal_date', str(date.today()))
            
            if not meal_type:
                flash('Meal type is required.', 'danger')
                return redirect(url_for('meals.add_meal'))
            
            if quantity <= 0:
                flash('Quantity must be greater than 0.', 'danger')
                return redirect(url_for('meals.add_meal'))
            
            if not food_id and external_item:
                ext_name = request.form.get('ext_name', '').strip()
                if not ext_name:
                    flash('External food name is required.', 'danger')
                    return redirect(url_for('meals.add_meal'))

                ext_calories = int(round(float(request.form.get('ext_calories', 0))))
                ext_protein_g = float(request.form.get('ext_protein_g', 0) or 0)
                ext_carbs_g = float(request.form.get('ext_carbs_g', 0) or 0)
                ext_fats_g = float(request.form.get('ext_fats_g', 0) or 0)
                ext_fiber_g = request.form.get('ext_fiber_g')
                ext_fiber_g = float(ext_fiber_g) if ext_fiber_g else None
                ext_sodium_mg = int(float(request.form.get('ext_sodium_mg', 0) or 0))
                ext_category = request.form.get('ext_category') or 'External'
                ext_serving_size = request.form.get('ext_serving_size') or '100g'
                ext_description = request.form.get('ext_description', '').strip()
                ext_source = request.form.get('ext_source', '').strip()

                ext_description_final = ext_description
                if ext_source:
                    ext_description_final = f"{ext_description_final} ({ext_source})" if ext_description_final else ext_source

                insert_food_query = """
                    INSERT INTO food_items
                    (name, description, calories, carbs_g, protein_g, fats_g, fiber_g, sodium_mg, category, serving_size)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """
                food_id = execute_query(
                    current_app,
                    insert_food_query,
                    (ext_name, ext_description_final, ext_calories, ext_carbs_g,
                     ext_protein_g, ext_fats_g, ext_fiber_g, ext_sodium_mg,
                     ext_category, ext_serving_size),
                    fetch_all=False,
                    return_lastrowid=True
                )
            
            if not food_id:
                flash('Food item is required.', 'danger')
                return redirect(url_for('meals.add_meal'))
            
            # Get food details
            food_query = "SELECT calories FROM food_items WHERE id = %s"
            food = execute_query(current_app, food_query, (food_id,), fetch_one=True, fetch_all=False)
            
            if not food:
                flash('Food item not found.', 'danger')
                return redirect(url_for('meals.add_meal'))
            
            calories_consumed = int(food['calories'] * quantity)
            
            # Insert meal
            insert_query = """
                INSERT INTO meals (user_id, food_id, meal_type, quantity, meal_date, calories_consumed)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            execute_query(current_app, insert_query, 
                        (user_id, food_id, meal_type, quantity, meal_date, calories_consumed),
                        fetch_all=False)
            
            # Update daily progress
            update_progress_query = """
                INSERT INTO daily_progress (user_id, progress_date, total_calories)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE total_calories = total_calories + %s
            """
            execute_query(current_app, update_progress_query,
                        (user_id, meal_date, calories_consumed, calories_consumed),
                        fetch_all=False)
            
            flash('Meal added successfully!', 'success')
            return redirect(url_for('main.dashboard'))
        
        except ValueError:
            flash('Invalid quantity entered.', 'danger')
        except Exception as e:
            logger.error(f"Error adding meal: {e}")
            flash('Error adding meal.', 'danger')
    
    try:
        selected_food_id = request.args.get('food_id', '')
        external_food = None

        if request.args.get('ext_name'):
            external_food = {
                'name': request.args.get('ext_name'),
                'description': request.args.get('ext_description', ''),
                'calories': request.args.get('ext_calories', 0),
                'protein_g': request.args.get('ext_protein_g', 0),
                'carbs_g': request.args.get('ext_carbs_g', 0),
                'fats_g': request.args.get('ext_fats_g', 0),
                'fiber_g': request.args.get('ext_fiber_g', 0),
                'sodium_mg': request.args.get('ext_sodium_mg', 0),
                'category': request.args.get('ext_category', 'External'),
                'serving_size': request.args.get('ext_serving_size', '100g'),
                'source': request.args.get('ext_source', 'External')
            }

        # Get all food items
        foods_query = "SELECT id, name, calories FROM food_items ORDER BY category, name"
        foods = execute_query(current_app, foods_query, fetch_all=True)
        
        context = {
            'foods': foods,
            'meal_date': str(date.today()),
            'selected_food_id': str(selected_food_id) if selected_food_id else '',
            'external_food': external_food,
            'page_title': 'Add Meal'
        }
        return render_template('meals/add_meal.html', **context)
    
    except Exception as e:
        logger.error(f"Error loading add meal page: {e}")
        flash('Error loading meal form.', 'danger')
        return redirect(url_for('main.dashboard'))


@meals_bp.route('/edit/<int:meal_id>', methods=['GET', 'POST'])
@login_required
def edit_meal(meal_id):
    """Edit a meal."""
    user_id = session['user_id']
    
    if request.method == 'POST':
        try:
            quantity = float(request.form.get('quantity', 1.0))
            meal_type = request.form.get('meal_type')
            
            if quantity <= 0:
                flash('Quantity must be greater than 0.', 'danger')
                return redirect(url_for('meals.edit_meal', meal_id=meal_id))
            
            # Get old meal for calorie difference
            old_meal_query = "SELECT calories_consumed, meal_date FROM meals WHERE id = %s AND user_id = %s"
            old_meal = execute_query(current_app, old_meal_query, (meal_id, user_id), 
                                    fetch_one=True, fetch_all=False)
            
            if not old_meal:
                flash('Meal not found.', 'danger')
                return redirect(url_for('main.dashboard'))
            
            # Get food details
            food_query = """
                SELECT f.calories FROM meals m
                JOIN food_items f ON m.food_id = f.id
                WHERE m.id = %s
            """
            food = execute_query(current_app, food_query, (meal_id,), fetch_one=True, fetch_all=False)
            
            new_calories = int(food['calories'] * quantity)
            calorie_difference = new_calories - old_meal['calories_consumed']
            
            # Update meal
            update_query = """
                UPDATE meals
                SET quantity = %s, meal_type = %s, calories_consumed = %s
                WHERE id = %s AND user_id = %s
            """
            execute_query(current_app, update_query,
                        (quantity, meal_type, new_calories, meal_id, user_id),
                        fetch_all=False)
            
            # Update daily progress
            if calorie_difference != 0:
                progress_query = """
                    UPDATE daily_progress
                    SET total_calories = total_calories + %s
                    WHERE user_id = %s AND progress_date = %s
                """
                execute_query(current_app, progress_query,
                            (calorie_difference, user_id, old_meal['meal_date']),
                            fetch_all=False)
            
            flash('Meal updated successfully!', 'success')
            return redirect(url_for('main.dashboard'))
        
        except ValueError:
            flash('Invalid quantity entered.', 'danger')
        except Exception as e:
            logger.error(f"Error updating meal: {e}")
            flash('Error updating meal.', 'danger')
    
    try:
        # Get meal details
        meal_query = """
            SELECT m.id, m.food_id, m.meal_type, m.quantity, f.name, f.calories
            FROM meals m
            JOIN food_items f ON m.food_id = f.id
            WHERE m.id = %s AND m.user_id = %s
        """
        meal = execute_query(current_app, meal_query, (meal_id, user_id),
                            fetch_one=True, fetch_all=False)
        
        if not meal:
            flash('Meal not found.', 'danger')
            return redirect(url_for('main.dashboard'))
        
        # Get all food items
        foods_query = "SELECT id, name, calories FROM food_items ORDER BY category, name"
        foods = execute_query(current_app, foods_query, fetch_all=True)
        
        context = {
            'meal': meal,
            'foods': foods,
            'page_title': 'Edit Meal'
        }
        return render_template('meals/edit_meal.html', **context)
    
    except Exception as e:
        logger.error(f"Error loading edit meal page: {e}")
        flash('Error loading meal.', 'danger')
        return redirect(url_for('main.dashboard'))


@meals_bp.route('/delete/<int:meal_id>', methods=['POST'])
@login_required
def delete_meal(meal_id):
    """Delete a meal."""
    user_id = session['user_id']
    
    try:
        # Get meal for calorie difference
        meal_query = "SELECT calories_consumed, meal_date FROM meals WHERE id = %s AND user_id = %s"
        meal = execute_query(current_app, meal_query, (meal_id, user_id),
                            fetch_one=True, fetch_all=False)
        
        if not meal:
            flash('Meal not found.', 'danger')
            return redirect(url_for('main.dashboard'))
        
        # Delete meal
        delete_query = "DELETE FROM meals WHERE id = %s AND user_id = %s"
        execute_query(current_app, delete_query, (meal_id, user_id), fetch_all=False)
        
        # Update daily progress
        progress_query = """
            UPDATE daily_progress
            SET total_calories = GREATEST(0, total_calories - %s)
            WHERE user_id = %s AND progress_date = %s
        """
        execute_query(current_app, progress_query,
                    (meal['calories_consumed'], user_id, meal['meal_date']),
                    fetch_all=False)
        
        flash('Meal deleted successfully!', 'success')
    
    except Exception as e:
        logger.error(f"Error deleting meal: {e}")
        flash('Error deleting meal.', 'danger')
    
    return redirect(url_for('main.dashboard'))


@meals_bp.route('/history')
@login_required
def history():
    """View meal history."""
    user_id = session['user_id']
    days = request.args.get('days', 30, type=int)
    
    try:
        foods_query = "SELECT id, name, calories FROM food_items ORDER BY category, name"
        foods = execute_query(current_app, foods_query, fetch_all=True)
        
        # Get user profile for calorie goal
        user_query = "SELECT daily_calorie_goal FROM users WHERE id = %s"
        user = execute_query(current_app, user_query, (user_id,), fetch_one=True, fetch_all=False)
        
        history_query = """
            SELECT DATE(m.meal_date) as meal_date, m.meal_type, f.name, f.calories, m.quantity
            FROM meals m
            JOIN food_items f ON m.food_id = f.id
            WHERE m.user_id = %s AND m.meal_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
            ORDER BY m.meal_date DESC, m.meal_type
        """
        history = execute_query(current_app, history_query, (user_id, days), fetch_all=True)
        
        calorie_goal = user['daily_calorie_goal'] or 2000
        totals_by_date = {}
        for meal in history:
            meal_date = meal['meal_date']
            if isinstance(meal_date, date):
                meal_date = meal_date.isoformat()
            else:
                meal_date = str(meal_date)
            totals_by_date[meal_date] = totals_by_date.get(meal_date, 0) + int(meal['calories'] * meal['quantity'])

        daily_totals = [
            {
                'progress_date': dt,
                'total_calories': total,
                'calorie_percentage': round(total / calorie_goal * 100, 1) if calorie_goal else 0
            }
            for dt, total in sorted(totals_by_date.items(), reverse=True)
        ]

        for entry in daily_totals:
            if isinstance(entry.get('progress_date'), date):
                entry['progress_date'] = entry['progress_date'].isoformat()
        
        context = {
            'history': history,
            'daily_totals': daily_totals,
            'selected_days': days,
            'calorie_goal': calorie_goal,
            'page_title': 'Meal History'
        }
        return render_template('meals/history.html', **context)
    
    except Exception as e:
        logger.error(f"Error loading meal history: {e}")
        flash('Error loading meal history.', 'danger')
        return redirect(url_for('main.dashboard'))
