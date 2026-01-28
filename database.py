import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

DATABASE = 'budgeting_app.db'

def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with required tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Expenses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✓ Database initialized successfully!")

def create_user(username, email, password):
    """Create a new user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        password_hash = generate_password_hash(password)
        cursor.execute(
            'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
            (username, email, password_hash)
        )
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return {'success': True, 'user_id': user_id}
    except sqlite3.IntegrityError as e:
        conn.close()
        if 'username' in str(e):
            return {'success': False, 'error': 'Username already exists'}
        elif 'email' in str(e):
            return {'success': False, 'error': 'Email already exists'}
        return {'success': False, 'error': 'User creation failed'}

def verify_user(email, password):
    """Verify user credentials"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return {
            'success': True,
            'user': {
                'id': user['id'],
                'username': user['username'],
                'email': user['email']
            }
        }
    return {'success': False, 'error': 'Invalid credentials'}

def get_user_by_id(user_id):
    """Get user by ID"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, username, email FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return dict(user)
    return None

def add_expense(user_id, title, category, amount, date):
    """Add an expense"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        'INSERT INTO expenses (user_id, title, category, amount, date) VALUES (?, ?, ?, ?, ?)',
        (user_id, title, category, float(amount), date)
    )
    conn.commit()
    expense_id = cursor.lastrowid
    conn.close()
    return expense_id

def get_user_expenses(user_id):
    """Get all expenses for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        'SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC',
        (user_id,)
    )
    expenses = cursor.fetchall()
    conn.close()
    
    return [dict(expense) for expense in expenses]

def update_expense(expense_id, user_id, title, category, amount, date):
    """Update an expense"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        '''UPDATE expenses 
           SET title = ?, category = ?, amount = ?, date = ?
           WHERE id = ? AND user_id = ?''',
        (title, category, float(amount), date, expense_id, user_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0

def delete_expense(expense_id, user_id):
    """Delete an expense"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        'DELETE FROM expenses WHERE id = ? AND user_id = ?',
        (expense_id, user_id)
    )
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0

def get_expense_analytics(user_id):
    """Get expense analytics for a user"""
    expenses = get_user_expenses(user_id)
    
    if not expenses:
        return {
            'total': 0,
            'by_category': {},
            'categories': {},
            'top_category': 'None',
            'top_amount': 0,
            'count': 0,
            'average': 0
        }
    
    total = sum(exp['amount'] for exp in expenses)
    categories = {}
    
    for exp in expenses:
        cat = exp['category']
        categories[cat] = categories.get(cat, 0) + exp['amount']
    
    top_category = max(categories.items(), key=lambda x: x[1]) if categories else ('None', 0)
    average = total / len(expenses) if expenses else 0
    
    return {
        'total': round(total, 2),
        'by_category': categories,  # For the chart
        'categories': categories,   # For compatibility
        'top_category': top_category[0],
        'top_amount': round(top_category[1], 2),
        'count': len(expenses),
        'average': round(average, 2)
    }

if __name__ == '__main__':
    init_db()
