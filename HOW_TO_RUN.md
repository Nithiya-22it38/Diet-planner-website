# 🚀 How to Run DietPlanner Pro

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure MySQL Database

Create the database:
```bash
mysql -u root -p
```

Then run in MySQL:
```sql
CREATE DATABASE diet_planner;
CREATE USER 'dp_user'@'localhost' IDENTIFIED BY 'diet123456';
GRANT ALL PRIVILEGES ON diet_planner.* TO 'dp_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

### 3. Create .env Configuration File

Create a file named `.env` in the project root:
```
FLASK_ENV=development
MYSQL_HOST=localhost
MYSQL_USER=dp_user
MYSQL_PASSWORD=diet123456
MYSQL_DB=diet_planner
MYSQL_PORT=3306
SECRET_KEY=your-dev-secret-key-here
PORT=5000
DEBUG=True
```

### 4. Run the Application

**Development (with auto-reload):**
```bash
python run.py
```

**Production (with Gunicorn):**
```bash
pip install gunicorn
gunicorn wsgi:app
```

### 5. Access the Application

Open your browser and go to:
```
http://localhost:5000
```

---

## ⚠️ Important Notes

❌ **DO NOT use:** `python app.py`
✅ **DO use:** `python run.py`

The `app.py` file conflicts with the `app/` package directory. Always use `run.py` for development!

---

## 🔧 Troubleshooting

### "Module not found" errors
- Make sure you've run `pip install -r requirements.txt`
- Verify you're using the correct Python environment
- Check that the `app/` folder structure exists

### "MySQL Connection Error"
- Verify MySQL server is running
- Check .env credentials match your MySQL setup
- Ensure the `diet_planner` database exists

### "Port 5000 already in use"
- Change PORT in .env to 5001 or 5002
- Or kill the process using port 5000

### Template not found errors
- Make sure you're running from the project root directory
- Verify `templates/` folder exists

---

## 📊 Next Steps

1. Create a user account via the registration page
2. Use the calorie calculator
3. Add meals and track calories
4. Check the dashboard for progress

Good luck! 🎉
