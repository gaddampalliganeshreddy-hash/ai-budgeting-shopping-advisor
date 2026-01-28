#!/usr/bin/env python3
"""
Comprehensive Test Suite for AI Budgeting & Shopping Advisor
Run this to verify everything works before deployment
"""

import sys
import os

def test_imports():
    """Test all required imports"""
    print("Testing imports...")
    try:
        from flask import Flask
        from werkzeug.security import generate_password_hash, check_password_hash
        import sqlite3
        import json
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_database():
    """Test database functionality"""
    print("\nTesting database...")
    try:
        import database as db
        
        # Clean start
        if os.path.exists('test_budgeting_app.db'):
            os.remove('test_budgeting_app.db')
        
        # Temporarily change database name
        original_db = db.DATABASE
        db.DATABASE = 'test_budgeting_app.db'
        
        # Initialize
        db.init_db()
        
        # Create user
        result = db.create_user("test", "test@test.com", "pass123")
        assert result['success'], "User creation failed"
        
        # Verify user
        result = db.verify_user("test@test.com", "pass123")
        assert result['success'], "User verification failed"
        user_id = result['user']['id']
        
        # Test empty analytics
        analytics = db.get_expense_analytics(user_id)
        assert 'total' in analytics, "Missing total"
        assert 'by_category' in analytics, "Missing by_category"
        assert 'average' in analytics, "Missing average"
        assert analytics['total'] == 0, "Total should be 0"
        
        # Add expense
        expense_id = db.add_expense(user_id, "Test", "Food", 100, "2026-01-28")
        assert expense_id > 0, "Expense creation failed"
        
        # Test analytics with data
        analytics = db.get_expense_analytics(user_id)
        assert analytics['total'] == 100, "Total incorrect"
        assert analytics['count'] == 1, "Count incorrect"
        assert analytics['average'] == 100, "Average incorrect"
        
        # Get expenses
        expenses = db.get_user_expenses(user_id)
        assert len(expenses) == 1, "Should have 1 expense"
        
        # Update expense
        success = db.update_expense(expense_id, user_id, "Updated", "Shopping", 200, "2026-01-28")
        assert success, "Update failed"
        
        # Delete expense
        success = db.delete_expense(expense_id, user_id)
        assert success, "Delete failed"
        
        # Cleanup
        db.DATABASE = original_db
        os.remove('test_budgeting_app.db')
        
        print("✓ Database tests passed")
        return True
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False

def test_app_logic():
    """Test app logic functions"""
    print("\nTesting app logic...")
    try:
        from app import generate_insights, search_products, SafeJSONEncoder
        import json
        
        # Test insights with empty data
        analytics = {
            'total': 0,
            'top_category': 'None',
            'top_amount': 0
        }
        insights = generate_insights(analytics)
        assert 'savings_tip' in insights, "Missing savings_tip"
        assert 'warning' in insights, "Missing warning"
        assert 'advice' in insights, "Missing advice"
        assert len(insights['savings_tip']) > 0, "Empty savings_tip"
        assert len(insights['advice']) > 0, "Empty advice"
        
        # Test insights with data
        analytics = {
            'total': 15000,
            'top_category': 'Food',
            'top_amount': 6000
        }
        insights = generate_insights(analytics)
        assert 'save' in insights['savings_tip'].lower(), "Should have savings tip"
        
        # Test product search
        products = search_products('headphone')
        assert len(products) > 0, "Should find products"
        
        # Test JSON encoder
        test_data = {'by_category': {'Food': 100}}
        encoded = json.dumps(test_data, cls=SafeJSONEncoder)
        assert 'Food' in encoded, "JSON encoding failed"
        
        print("✓ App logic tests passed")
        return True
    except Exception as e:
        print(f"✗ App logic test failed: {e}")
        return False

def test_templates():
    """Test template rendering"""
    print("\nTesting templates...")
    try:
        from jinja2 import Environment, FileSystemLoader
        
        env = Environment(loader=FileSystemLoader('templates'))
        templates = ['base.html', 'login.html', 'signup.html', 
                    'dashboard.html', 'expenses.html', 'chat.html']
        
        for template_name in templates:
            template = env.get_template(template_name)
            assert template, f"Failed to load {template_name}"
        
        print("✓ Template tests passed")
        return True
    except Exception as e:
        print(f"✗ Template test failed: {e}")
        return False

def test_routes():
    """Test Flask routes"""
    print("\nTesting routes...")
    try:
        from app import app
        import database as db
        
        # Clean database
        if os.path.exists('test_budgeting_app.db'):
            os.remove('test_budgeting_app.db')
        
        db.DATABASE = 'test_budgeting_app.db'
        db.init_db()
        
        with app.test_client() as client:
            # Test public routes
            response = client.get('/login')
            assert response.status_code == 200, "Login page failed"
            
            response = client.get('/signup')
            assert response.status_code == 200, "Signup page failed"
            
            # Test signup
            response = client.post('/signup', data={
                'username': 'testuser',
                'email': 'test@test.com',
                'password': 'pass123',
                'confirm_password': 'pass123'
            }, follow_redirects=True)
            assert response.status_code == 200, "Signup failed"
            
            # Test login
            response = client.post('/login', data={
                'email': 'test@test.com',
                'password': 'pass123'
            }, follow_redirects=False)
            assert response.status_code == 302, "Login should redirect"
            
            # Test authenticated routes
            with client.session_transaction() as sess:
                sess['user_id'] = 1
                sess['username'] = 'testuser'
                sess['email'] = 'test@test.com'
            
            response = client.get('/dashboard')
            assert response.status_code == 200, "Dashboard failed"
            
            response = client.get('/expenses')
            assert response.status_code == 200, "Expenses page failed"
            
            response = client.get('/chat')
            assert response.status_code == 200, "Chat page failed"
        
        # Cleanup
        os.remove('test_budgeting_app.db')
        db.DATABASE = 'budgeting_app.db'
        
        print("✓ Route tests passed")
        return True
    except Exception as e:
        print(f"✗ Route test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_static_files():
    """Test static files exist"""
    print("\nTesting static files...")
    try:
        assert os.path.exists('static/css/style.css'), "CSS file missing"
        assert os.path.exists('static/js/main.js'), "JS file missing"
        
        # Check file sizes
        css_size = os.path.getsize('static/css/style.css')
        js_size = os.path.getsize('static/js/main.js')
        
        assert css_size > 1000, "CSS file too small"
        assert js_size > 1000, "JS file too small"
        
        print("✓ Static file tests passed")
        return True
    except Exception as e:
        print(f"✗ Static file test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("AI Budgeting & Shopping Advisor - Comprehensive Test Suite")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_database,
        test_app_logic,
        test_templates,
        test_routes,
        test_static_files
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"✗ Test crashed: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Tests passed: {passed}/{total}")
    
    if all(results):
        print("\n🎉 ALL TESTS PASSED! App is ready to run!")
        print("\nTo start the app, run:")
        print("  python app.py")
        return 0
    else:
        print("\n⚠️  SOME TESTS FAILED. Please review the errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
