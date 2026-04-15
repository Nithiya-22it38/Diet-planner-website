"""
DEPRECATED: Use run.py instead.
This file is kept for backward compatibility only.
To run the application, execute: python run.py
"""

if __name__ == '__main__':
    import sys
    print("ERROR: Please use 'python run.py' to start the application, not 'python app.py'")
    print("The app.py file conflicts with the app/ package. Using run.py instead...")
    sys.exit(1)

if __name__ == '__main__':
    if not os.path.exists('users.db'):
        init_db()
    app.run(debug=True)
