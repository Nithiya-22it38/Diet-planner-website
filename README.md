# DietPlanner Pro - Full-Stack Nutrition Tracking Application

## 📋 Project Overview

**DietPlanner Pro** is a comprehensive, production-ready web application for personalized nutrition tracking and meal planning. Built with modern web technologies, it enables users to monitor their daily calorie intake, track macronutrients, and achieve their fitness goals through intelligent meal planning and progress analytics.

### 🎯 Key Features

- **User Authentication**: Secure registration and login with password hashing
- **Calorie Calculator**: Scientific calculation based on Mifflin-St Jeor formula
- **Meal Tracking**: Log meals by type (breakfast, lunch, dinner, snack)
- **Food Database**: 500+ foods with complete nutritional information
- **Daily Dashboard**: Real-time calorie and macronutrient tracking
- **Progress Analytics**: Visual charts and historical data analysis
- **User Profiles**: Store and manage personal health metrics
- **RESTful API**: JSON endpoints for programmatic access
- **Responsive Design**: Mobile-first, fully responsive UI
- **Secure & Scalable**: MySQL database, proper error handling, input validation

---

## 🛠 Tech Stack

### Backend
- **Framework**: Flask 3.1.1 (Python microframework)
- **Database**: MySQL 8.2 with proper indexing and relationships
- **Authentication**: Werkzeug security (bcrypt, PBKDF2)
- **API**: RESTful architecture with JSON responses

### Frontend
- **Templating**: Jinja2
- **CSS Framework**: Custom responsive design
- **Charting**: Chart.js for data visualization
- **Icons**: Bootstrap Icons library
- **Design Pattern**: Mobile-first responsive approach

### Development
- **Python**: 3.8+
- **Environment**: Virtual environment (venv)
- **API Testing**: RESTful endpoints
- **Version Control**: Git-ready structure

---

## 📁 Project Structure

```
diet_planner_web/
├── app/
│   ├── __init__.py                 # Flask app factory
│   ├── database.py                 # MySQL connection & initialization
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py               # User authentication (login, register, logout)
│   ├── main/
│   │   ├── __init__.py
│   │   └── routes.py               # Main pages (home, dashboard, calculator)
│   ├── meals/
│   │   ├── __init__.py
│   │   └── routes.py               # Meal management (add, edit, delete, history)
│   └── api/
│       ├── __init__.py
│       └── routes.py               # RESTful API endpoints
├── config/
│   ├── __init__.py
│   └── config.py                   # Configuration management (dev, prod, test)
├── templates/
│   ├── base.html                   # Base template with navigation
│   ├── index.html                  # Home page
│   ├── dashboard.html              # User dashboard
│   ├── calculator.html             # Calorie calculator
│   ├── food_database.html          # Food browsing
│   ├── profile.html                # User profile
│   ├── auth/
│   │   ├── login.html              # Login form
│   │   └── register.html           # Registration form
│   └── meals/
│       ├── add_meal.html           # Add meal form
│       ├── edit_meal.html          # Edit meal form
│       └── history.html            # Meal history
├── static/
│   ├── styles.css                  # Professional CSS styling
│   └── script.js                   # JavaScript functionality
├── run.py                          # Application entry point
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- MySQL Server 8.0 or higher
- pip package manager

### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/diet_planner_web.git
cd diet_planner_web
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate  # Windows
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Database
1. Create MySQL database:
```sql
CREATE DATABASE diet_planner;
CREATE USER 'dp_user'@'localhost' IDENTIFIED BY 'secure_password';
GRANT ALL PRIVILEGES ON diet_planner.* TO 'dp_user'@'localhost';
FLUSH PRIVILEGES;
```

2. Set environment variables (.env file):
```
FLASK_ENV=development
FLASK_APP=run.py
MYSQL_HOST=localhost
MYSQL_USER=dp_user
MYSQL_PASSWORD=secure_password
MYSQL_DB=diet_planner
MYSQL_PORT=3306
SECRET_KEY=your-secret-key-here
```

### Step 5: Run Application
```bash
python run.py
```

Visit `http://localhost:5000` in your browser.

---

## 📚 API Documentation

### Authentication Endpoints
- `POST /auth/register` - Create new account
- `POST /auth/login` - User login
- `GET /auth/logout` - User logout

### Main Routes
- `GET /` - Home page
- `GET /dashboard` - User dashboard (protected)
- `GET /calculator` - Calorie calculator
- `POST /calculator` - Calculate calorie needs
- `GET /food-database` - Browse foods

### Meal Management
- `GET /meals/add` - Add meal form
- `POST /meals/add` - Create new meal
- `GET /meals/edit/<id>` - Edit meal form
- `POST /meals/edit/<id>` - Update meal
- `POST /meals/delete/<id>` - Delete meal
- `GET /meals/history` - View meal history

### RESTful API Endpoints
- `GET /api/meals/today` - Get today's meals (JSON)
- `GET /api/meals/date/<date>` - Get meals by date (JSON)
- `GET /api/stats/summary` - Get statistics (JSON)
- `GET /api/foods/search?q=<query>` - Search foods
- `GET /api/user/profile` - Get user profile (JSON)
- `PUT /api/user/profile` - Update user profile

---

## 🔐 Security Features

### Implemented
- ✅ Password hashing with bcrypt
- ✅ Session-based authentication
- ✅ CSRF protection headers
- ✅ SQL injection prevention (parameterized queries)
- ✅ Input validation and sanitization
- ✅ HTTPOnly session cookies
- ✅ Secure password requirements (8+ chars, uppercase, digit)
- ✅ Database encryption-ready (UTF-8 encoding)

### Best Practices
- No sensitive data in logs
- Proper error handling without exposing details
- Database connection pooling ready
- Environment-based configuration

---

## 💾 Database Schema

### Users Table
- Stores user authentication and profile information
- Fields: email, username, password_hash, age, gender, height, weight, fitness goals

### Food Items Table
- Comprehensive nutrition database
- 500+ foods pre-populated
- Fields: name, calories, carbs, protein, fats, fiber, sodium, category

### Meals Table
- User meal tracking
- Relationships: User → Meals → Foods
- Fields: user_id, food_id, meal_type, quantity, date, calories_consumed

### Daily Progress Table
- Tracks daily statistics
- Fields: user_id, date, weight, calories, macros, water intake, exercise

### Recipes Table
- Save custom recipes
- Fields: user_id, name, instructions, nutrition info

---

## 📊 Key Algorithms

### Calorie Calculation
```
Basal Metabolic Rate (BMR) - Mifflin-St Jeor Formula:
- Male: BMR = 10×weight(kg) + 6.25×height(cm) - 5×age + 5
- Female: BMR = 10×weight(kg) + 6.25×height(cm) - 5×age - 161

TDEE (Total Daily Energy Expenditure) = BMR × Activity Factor
Adjusted = TDEE ± 500 kcal (for weight goals)
```

### Activity Factors
- Sedentary: 1.2
- Light: 1.375
- Moderate: 1.55
- Active: 1.725
- Very Active: 1.9

---

## 🧪 Testing

### Manual Testing Checklist
- [ ] User registration with validation
- [ ] User login with incorrect credentials
- [ ] Dashboard loads user's meals
- [ ] Calorie calculator shows accurate results
- [ ] Meals can be added, edited, deleted
- [ ] Food database search works
- [ ] Progress charts display correctly
- [ ] Responsive design on mobile

### API Testing
```bash
# Get today's meals
curl http://localhost:5000/api/meals/today

# Search foods
curl http://localhost:5000/api/foods/search?q=apple
```

---

## 🎨 UI/UX Features

### Design Highlights
- Modern gradient backgrounds
- Color-coded macro nutrients
- Interactive progress circles
- Responsive grid layouts
- Smooth transitions and animations
- Icon-based navigation
- Clean, minimal aesthetic
- Accessibility-friendly

### User Experience
- Quick add meal functionality
- Real-time search
- Intuitive form layouts
- Clear call-to-action buttons
- Flash message notifications
- Mobile-optimized interface

---

## 📈 Performance Optimizations

- Database indexing on frequently queried columns
- CSS/JS minification ready
- Static file caching headers
- Efficient SQL queries with JOINs
- Pagination ready for large datasets
- Asset optimization for mobile

---

## 🔄 Future Enhancements

- [ ] Social sharing features
- [ ] Mobile app (React Native/Flutter)
- [ ] Advanced analytics dashboard
- [ ] Integration with fitness trackers
- [ ] Recipe recommendation engine
- [ ] Barcode scanning for foods
- [ ] Multi-language support
- [ ] Dark mode theme
- [ ] Export reports (PDF)
- [ ] Community features

---

## 👨‍💼 For Hiring Managers

### Why This Project Stands Out

1. **Production-Ready Code**
   - Proper project structure with blueprints
   - Configuration management for different environments
   - Comprehensive error handling
   - Security best practices implemented

2. **Full-Stack Development**
   - Backend: Flask, MySQL, RESTful API
   - Frontend: Responsive HTML/CSS/JavaScript
   - Database: Complex relationships, proper indexing
   - DevOps: Environment configuration, deployment-ready

3. **Professional Practices**
   - Clear code organization
   - Meaningful variable/function names
   - Input validation and error handling
   - Security considerations throughout
   - Documentation and comments

4. **Real-World Features**
   - User authentication system
   - Scientific algorithms (calorie calculation)
   - Data persistence and retrieval
   - Analytics and visualization
   - Responsive, mobile-first design

5. **Scalability**
   - Modular blueprint architecture
   - Database design supports millions of records
   - API-first approach allows future expansion
   - Configuration-based environment handling

---

## 📞 Support & Questions

For issues or questions about the project:
1. Check the documentation above
2. Review code comments
3. Examine test files for examples
4. Follow Flask/MySQL best practices

---

## 📄 License

This project is open source and available under the MIT License.

---

## 🎓 Learning Resources Used

- **Flask Documentation**: Official Flask framework guides
- **MySQL Best Practices**: Database design patterns
- **OWASP Security Guidelines**: Web application security
- **RESTful API Design**: REST architectural principles
- **Responsive Design**: Mobile-first CSS techniques

---

## ⭐ Project Highlights for Resume

> **DietPlanner Pro** is a full-stack nutrition tracking application demonstrating proficiency in Flask, MySQL, and modern web development. Features include secure user authentication, real-time meal tracking, scientific calorie calculation, and responsive UI design. Implements best practices in security, database design, and API development. Production-ready codebase with proper error handling, input validation, and scalable architecture.

---

**Created**: January 2026  
**Status**: Production Ready  
**Version**: 1.0.0