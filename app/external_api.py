"""External food API integration helpers."""
import json
import logging
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)


def fetch_external_food_items(query_text, page_size=20):
    """Fetch food items from an external food API.

    Prefer Edamam when API credentials are configured, otherwise fall back
    to Open Food Facts and filter for India-related records.
    """
    if not query_text:
        return []

    app_id = os.getenv('EDAMAM_APP_ID')
    app_key = os.getenv('EDAMAM_APP_KEY')

    if app_id and app_key:
        return fetch_edamam_food_items(query_text, page_size, app_id, app_key)

    return fetch_openfoodfacts_items(query_text, page_size)


def fetch_edamam_food_items(query_text, page_size, app_id, app_key):
    api_url = 'https://api.edamam.com/api/food-database/v2/parser'
    params = {
        'ingr': query_text,
        'app_id': app_id,
        'app_key': app_key,
        'nutrition-type': 'logging',
        'category': 'generic-foods'
    }
    url = f"{api_url}?{urlencode(params)}"
    request_obj = Request(url, headers={'User-Agent': 'DietPlanner/1.0'})

    try:
        with urlopen(request_obj, timeout=10) as response:
            payload = response.read().decode('utf-8')
            data = json.loads(payload)
    except (HTTPError, URLError, ValueError, json.JSONDecodeError) as exc:
        logger.error(f"Edamam food API request failed: {exc}")
        return []

    hints = data.get('hints', [])[:page_size]
    results = []

    for item in hints:
        food = item.get('food', {})
        nutrients = food.get('nutrients', {})
        name = food.get('label') or food.get('foodId') or 'Unknown Food'
        category = food.get('category') or food.get('categoryLabel') or 'External'
        serving_size = '100g'
        if food.get('servingSizes'):
            try:
                serving_size = f"{food['servingSizes'][0].get('quantity', 100)}{food['servingSizes'][0].get('unit', 'g')}"
            except Exception:
                serving_size = '100g'

        results.append({
            'name': name,
            'description': food.get('foodContentsLabel', '') or food.get('category', ''),
            'calories': int(round(nutrients.get('ENERC_KCAL', 0))),
            'protein_g': round(nutrients.get('PROCNT', 0), 2),
            'carbs_g': round(nutrients.get('CHOCDF', 0), 2),
            'fats_g': round(nutrients.get('FAT', 0), 2),
            'fiber_g': round(nutrients.get('FIBTG', 0), 2),
            'sugar_g': 0,
            'sodium_mg': 0,
            'category': category,
            'serving_size': serving_size,
            'source': 'Edamam'
        })

    return results


def fetch_openfoodfacts_items(query_text, page_size):
    api_url = 'https://world.openfoodfacts.org/cgi/search.pl'
    params = {
        'search_terms': query_text,
        'search_simple': 1,
        'action': 'process',
        'json': 1,
        'countries': 'India',
        'page_size': page_size
    }
    url = f"{api_url}?{urlencode(params)}"
    request_obj = Request(url, headers={'User-Agent': 'DietPlanner/1.0'})

    try:
        with urlopen(request_obj, timeout=10) as response:
            payload = response.read().decode('utf-8')
            data = json.loads(payload)
    except (HTTPError, URLError, ValueError, json.JSONDecodeError) as exc:
        logger.error(f"Open Food Facts API request failed: {exc}")
        return []

    results = []
    for product in data.get('products', []):
        nutriments = product.get('nutriments', {})

        def parse_float(key):
            try:
                value = nutriments.get(key)
                return float(value) if value is not None else 0
            except (ValueError, TypeError):
                return 0

        def parse_int(key):
            try:
                value = nutriments.get(key)
                return int(round(float(value))) if value is not None else 0
            except (ValueError, TypeError):
                return 0

        calories = parse_float('energy-kcal_100g') or parse_float('energy_100g')
        name = product.get('product_name') or product.get('generic_name') or product.get('brands') or 'Unknown Food'
        category = ''
        if product.get('categories'):
            category = product['categories'].split(',')[0].strip()

        results.append({
            'name': name,
            'description': product.get('generic_name') or product.get('categories') or '',
            'calories': int(round(calories)) if calories else 0,
            'protein_g': round(parse_float('proteins_100g'), 2),
            'carbs_g': round(parse_float('carbohydrates_100g'), 2),
            'fats_g': round(parse_float('fat_100g'), 2),
            'fiber_g': round(parse_float('fiber_100g'), 2),
            'sugar_g': round(parse_float('sugars_100g'), 2),
            'sodium_mg': parse_int('sodium_100g'),
            'category': category or 'External',
            'serving_size': product.get('serving_size') or '100g',
            'source': 'Open Food Facts'
        })

    return results
