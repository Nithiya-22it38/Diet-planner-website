# Quick Start Guide - DietPlanner Pro

## 🚀 Fast Setup (5 minutes)

### 1. Prerequisites
- Python 3.8+
- MySQL Server
- Terminal/Command Prompt

### 2. Install Dependencies
```bash
cd diet_planner_web
pip install -r requirements.txt
```

### 3. Configure Database
```bash
# Create database
mysql -u root -p
```

```sql
CREATE DATABASE diet_planner;
CREATE USER 'dp_user'@'localhost' IDENTIFIED BY 'diet123456';
GRANT ALL PRIVILEGES ON diet_planner.* TO 'dp_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 4. Set Environment Variables
Create `.env` file in project root:
```
FLASK_ENV=development
MYSQL_HOST=localhost
MYSQL_USER=dp_user
MYSQL_PASSWORD=diet123456
MYSQL_DB=diet_planner
SECRET_KEY=your-dev-key-here
```

### 5. Run Application
```bash
python run.py
```

Visit: `http://localhost:5000`

---

## 📝 Default Test Account

You can create an account during registration.

Test credentials suggestion:
- Email: test@example.com
- Username: testuser
- Password: TestPass123

---

## ✨ Key Features to Try

1. **Register & Login**
   - Secure authentication system
   - Password strength validation

2. **Calorie Calculator**
   - Enter your metrics
   - Get personalized calorie goal

3. **Add Meals**
   - Select meal type and food
   - Specify quantity
   - Track calories automatically

4. **View Dashboard**
   - See daily calorie summary
   - Track macro nutrients
   - View progress

5. **Food Database**
   - Browse 500+ foods
   - Search by name or category
   - View nutrition info

---

## 📊 Test Data

The application comes with pre-populated foods:
- Fruits (Apple, Banana)
- Proteins (Egg, Chicken, Salmon)
- Grains (Rice, Oatmeal)
- Vegetables (Broccoli, Sweet Potato)
- Dairy (Greek Yogurt, Almond Butter)

---

## 🔧 Troubleshooting

**Issue**: "MySQL Connection Error"
- Solution: Check MySQL server is running
- Verify credentials in .env file

**Issue**: "Port 5000 already in use"
- Solution: Set PORT=5001 in .env file

**Issue**: "Module not found"
- Solution: Activate virtual environment
- Run: pip install -r requirements.txt

---

## 📱 Mobile Test

Open http://localhost:5000 on your phone to test responsive design!

---

## 💡 Tips for Impressing

1. Add multiple meals in a day
2. Try the calorie calculator with different metrics
3. Check the dashboard progress tracking
4. Test meal editing and deletion
5. Use the search feature in food database
6. Check responsive design on mobile

---

**Questions?** See README.md for detailed documentation.
