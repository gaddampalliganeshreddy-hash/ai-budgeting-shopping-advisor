from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from functools import wraps
import database as db
from datetime import datetime
import os
import json
from products import PRODUCTS

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Custom JSON encoder for handling edge cases
class SafeJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)

app.json_encoder = SafeJSONEncoder

# Initialize database on startup
db.init_db()

def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    """Landing page - redirect to dashboard if logged in, otherwise login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        result = db.verify_user(email, password)
        
        if result['success']:
            session['user_id'] = result['user']['id']
            session['username'] = result['user']['username']
            session['email'] = result['user']['email']
            return redirect(url_for('dashboard'))
        else:
            flash(result['error'], 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
        else:
            result = db.create_user(username, email, password)
            
            if result['success']:
                flash('Account created successfully! Please login.', 'success')
                return redirect(url_for('login'))
            else:
                flash(result['error'], 'error')
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """Logout"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    user_id = session.get('user_id')
    analytics = db.get_expense_analytics(user_id)
    
    # Generate AI insights
    insights = generate_insights(analytics)
    
    return render_template('dashboard.html', 
                         username=session.get('username'),
                         analytics=analytics,
                         insights=insights)

@app.route('/expenses')
@login_required
def expenses():
    """Expense tracker page"""
    user_id = session.get('user_id')
    user_expenses = db.get_user_expenses(user_id)
    analytics = db.get_expense_analytics(user_id)
    
    return render_template('expenses.html',
                         username=session.get('username'),
                         expenses=user_expenses,
                         analytics=analytics)

@app.route('/api/expenses', methods=['POST'])
@login_required
def add_expense_api():
    """API endpoint to add expense"""
    user_id = session.get('user_id')
    data = request.json
    
    expense_id = db.add_expense(
        user_id,
        data['title'],
        data['category'],
        data['amount'],
        data['date']
    )
    
    return jsonify({'success': True, 'expense_id': expense_id})

@app.route('/api/expenses/<int:expense_id>', methods=['PUT'])
@login_required
def update_expense_api(expense_id):
    """API endpoint to update expense"""
    user_id = session.get('user_id')
    data = request.json
    
    success = db.update_expense(
        expense_id,
        user_id,
        data['title'],
        data['category'],
        data['amount'],
        data['date']
    )
    
    return jsonify({'success': success})

@app.route('/api/expenses/<int:expense_id>', methods=['DELETE'])
@login_required
def delete_expense_api(expense_id):
    """API endpoint to delete expense"""
    user_id = session.get('user_id')
    success = db.delete_expense(expense_id, user_id)
    
    return jsonify({'success': success})

@app.route('/api/analytics')
@login_required
def get_analytics_api():
    """API endpoint to get analytics"""
    user_id = session.get('user_id')
    analytics = db.get_expense_analytics(user_id)
    insights = generate_insights(analytics)
    
    return jsonify({'analytics': analytics, 'insights': insights})

@app.route('/chat')
@login_required
def chat():
    """AI Shopping chatbot page"""
    return render_template('chat.html', username=session.get('username'))

@app.route('/api/chat', methods=['POST'])
@login_required
def chat_api():
    """API endpoint for highly intelligent conversational AI shopping assistant"""
    data = request.json
    query = data.get('query', '').lower().strip()
    
    if not query:
        return jsonify({
            'type': 'text',
            'message': "Hey! I'm here to help! 😊 You can ask me anything - search for products, compare items, get recommendations, or just chat! What's on your mind?"
        })
    
    # Advanced conversational patterns
    greetings = ['hi', 'hello', 'hey', 'hii', 'hiii', 'hola', 'namaste', 'good morning', 'good afternoon', 'good evening', 'sup', 'yo', 'wassup', "what's up", 'whats up']
    thanks = ['thanks', 'thank you', 'thankyou', 'thx', 'ty', 'appreciate it', 'thank u', 'thnx']
    how_are_you = ['how are you', 'how r u', 'how are u', 'how r you', 'hows it going', 'how is it going', 'how do you do', 'whats up', "what's up"]
    who_are_you = ['who are you', 'what are you', 'who r u', 'what r u', 'your name', 'introduce yourself', 'tell me about yourself', 'what do you do']
    bye = ['bye', 'goodbye', 'see you', 'see ya', 'cya', 'later', 'bye bye', 'gotta go', 'have to go']
    
    # Recommendation requests
    recommend = ['recommend', 'suggest', 'what should i buy', 'what should i get', 'help me choose', 'help me find', 'looking for', 'need', 'want']
    best = ['best', 'top', 'highest rated', 'most popular', 'which is better', 'compare']
    cheap = ['cheap', 'budget', 'affordable', 'inexpensive', 'low price', 'under', 'less than']
    expensive = ['expensive', 'premium', 'luxury', 'high end', 'flagship', 'best quality']
    
    import random
    
    # === GREETINGS ===
    if any(greeting in query for greeting in greetings):
        responses = [
            "Hey there! 👋 I'm your super smart AI shopping assistant! I can help you find products, compare prices, give recommendations, or just chat! What are you interested in today?",
            "Hello! 😊 Great to see you! I've got 150+ products and I'm ready to help! Need a phone? Laptop? Shoes? Or just want to browse? Tell me!",
            "Hi! 🎉 I'm here and ready to be your shopping buddy! I know all about our products and can help you make the best choice. What catches your eye?",
            "Hey! 🌟 Welcome! I'm like having a tech-savvy friend who knows everything about shopping! What can I help you discover today?",
            "Hii! 💫 So happy you're here! Whether you need something specific or just exploring, I'm here to help! What's your vibe today - tech, fashion, home stuff?"
        ]
        return jsonify({'type': 'text', 'message': random.choice(responses)})
    
    # === THANKS ===
    if any(thank in query for thank in thanks):
        responses = [
            "You're so welcome! 😊 I love helping! Need anything else? I'm here all day!",
            "Happy to help! 🎉 That's what I'm here for! Want to explore more products or ask me anything else?",
            "My pleasure! 💙 Helping you shop is literally what I live for! Any other questions?",
            "Anytime! ✨ I'm always here to make your shopping easier and more fun! What else can I do for you?",
            "Of course! 🌟 I'm thrilled I could help! Feel free to ask me anything else - no question is too small!"
        ]
        return jsonify({'type': 'text', 'message': random.choice(responses)})
    
    # === HOW ARE YOU ===
    if any(how in query for how in how_are_you):
        responses = [
            "I'm doing fantastic! 😊 Thanks for asking! I'm super excited to help you find awesome products today! What interests you?",
            "I'm absolutely wonderful! 🌟 Ready to help you discover amazing deals and products! What can I help you find?",
            "I'm great, thanks! 💪 Fully charged and ready to be your shopping guide! Looking for anything specific?",
            "I'm excellent! 🎉 Every day is a good day when I get to help people shop smart! What are you shopping for today?",
            "I'm doing amazing! ✨ I love talking about products! Are you looking for something specific or just browsing?"
        ]
        return jsonify({'type': 'text', 'message': random.choice(responses)})
    
    # === WHO ARE YOU ===
    if any(who in query for who in who_are_you):
        return jsonify({
            'type': 'text',
            'message': "Great question! 🤖 I'm your AI Shopping Assistant - think of me as your personal shopping expert! I have detailed knowledge of 150+ products across:\n\n📱 Electronics (phones, laptops, smartwatches)\n👕 Fashion (clothing, shoes, accessories)\n🍳 Kitchen (appliances, cookware)\n🏋️ Sports & Fitness equipment\n💄 Beauty & Personal Care\n🍕 Food & Groceries\n🏠 Home & Furniture\n🎮 Toys & Games\n\nI can search products, compare prices, give personalized recommendations, and answer any questions! What would you like to explore?"
        })
    
    # === GOODBYE ===
    if any(b in query for b in bye):
        responses = [
            "Bye! 👋 Come back anytime you need shopping help! Happy spending! 🛍️",
            "See you later! 😊 Hope I helped! Feel free to return whenever you need product advice!",
            "Goodbye! 🌟 It was great helping you! Come back soon for more shopping assistance!",
            "Take care! ✨ I'll be here whenever you need me! Happy shopping!"
        ]
        return jsonify({'type': 'text', 'message': random.choice(responses)})
    
    # === HELP ===
    if 'help' in query or 'what can you do' in query or 'how do you work' in query:
        return jsonify({
            'type': 'text',
            'message': "I'm super smart and can help in many ways! 🧠\n\n**I can:**\n• 🔍 Search for any product (try: 'phone', 'laptop', 'shoes')\n• 💰 Find budget options (try: 'cheap headphones', 'budget laptop')\n• 🌟 Recommend the best items (try: 'best phone', 'top rated shoes')\n• ⚖️ Compare products (try: 'samsung vs iphone')\n• 🎯 Give personalized suggestions (tell me what you need!)\n• 💬 Just chat and answer questions!\n\n**Popular searches:**\n📱 Electronics | 👕 Fashion | 🍳 Kitchen | 🏋️ Sports | 💄 Beauty\n\nWhat would you like to try?"
        })
    
    # === RECOMMENDATION REQUESTS ===
    if any(word in query for word in recommend):
        if 'phone' in query or 'mobile' in query:
            return jsonify({
                'type': 'text',
                'message': "Great! Let me recommend some phones! 📱\n\n**Budget (<₹30k):** OnePlus 12, Realme 12 Pro Plus\n**Mid-range (₹30-80k):** Xiaomi 14 Pro, Google Pixel 8 Pro\n**Premium (>₹80k):** iPhone 15 Pro Max, Samsung Galaxy S24 Ultra\n\nWant me to show you specific options? Or tell me your budget and preferences!"
            })
        elif 'laptop' in query or 'computer' in query:
            return jsonify({
                'type': 'text',
                'message': "Looking for a laptop? I can help! 💻\n\n**Budget (<₹50k):** HP Pavilion, Acer Aspire\n**Performance (₹50-100k):** Lenovo ThinkPad, Dell XPS\n**Premium (>₹100k):** MacBook Air M3, Asus TUF Gaming\n\nWhat will you use it for? Work, gaming, or everyday use?"
            })
        else:
            return jsonify({
                'type': 'text',
                'message': "I'd love to recommend something perfect for you! 🎯 To give you the best suggestions, tell me:\n• What category? (electronics, fashion, kitchen, etc.)\n• Your budget range?\n• What will you use it for?\n\nOr just tell me what you're looking for and I'll help!"
            })
    
    # === BEST/TOP QUERIES ===
    if any(word in query for word in best):
        matching = search_products(query)
        if matching:
            # Sort by rating
            top_products = sorted(matching, key=lambda x: x['rating'], reverse=True)[:5]
            message = f"Here are the TOP {len(top_products)} highest-rated products! ⭐\n\nThese are customer favorites with excellent reviews!"
            return jsonify({
                'type': 'products',
                'message': message,
                'products': top_products
            })
    
    # === CHEAP/BUDGET QUERIES ===
    if any(word in query for word in cheap):
        matching = search_products(query)
        if matching:
            # Sort by price (lowest first)
            budget_products = sorted(matching, key=lambda x: x['price'])[:8]
            message = f"Here are the most AFFORDABLE options! 💰\n\nGreat value for money without compromising quality!"
            return jsonify({
                'type': 'products',
                'message': message,
                'products': budget_products
            })
    
    # === EXPENSIVE/PREMIUM QUERIES ===
    if any(word in query for word in expensive):
        matching = search_products(query)
        if matching:
            # Sort by price (highest first)
            premium_products = sorted(matching, key=lambda x: x['price'], reverse=True)[:8]
            message = f"Here are the PREMIUM flagship products! 💎\n\nTop-of-the-line quality and features!"
            return jsonify({
                'type': 'products',
                'message': message,
                'products': premium_products
            })
    
    # === COMPARISON QUERIES ===
    if ' vs ' in query or ' or ' in query or 'compare' in query:
        words = query.replace(' vs ', ' ').replace(' or ', ' ').replace('compare', '').split()
        if len(words) >= 2:
            products1 = search_products(words[0])
            products2 = search_products(words[1])
            
            if products1 and products2:
                comparison = f"Great question! Let me compare {words[0]} vs {words[1]}! ⚖️\n\n"
                
                if products1[0]['price'] < products2[0]['price']:
                    comparison += f"💰 **Price:** {words[0].title()} is cheaper (₹{products1[0]['price']}) vs ₹{products2[0]['price']}\n"
                else:
                    comparison += f"💰 **Price:** {words[1].title()} is cheaper (₹{products2[0]['price']}) vs ₹{products1[0]['price']}\n"
                
                if products1[0]['rating'] > products2[0]['rating']:
                    comparison += f"⭐ **Rating:** {words[0].title()} has better reviews ({products1[0]['rating']} vs {products2[0]['rating']})\n"
                else:
                    comparison += f"⭐ **Rating:** {words[1].title()} has better reviews ({products2[0]['rating']} vs {products1[0]['rating']})\n"
                
                comparison += f"\nWant to see both? Just ask!"
                
                return jsonify({'type': 'text', 'message': comparison})
    
    # === SMART PRODUCT SEARCH ===
    matching_products = search_products(query)
    
    if matching_products:
        count = len(matching_products)
        category_found = matching_products[0]['category'] if matching_products else ""
        
        # Smart contextual responses based on query
        if 'show' in query or 'see' in query or 'look' in query:
            intros = [
                f"Sure! Here are {count} {category_found} products for you to check out! 👀",
                f"Coming right up! {count} {category_found} items to browse! 🎉",
                f"Absolutely! Found {count} {category_found} options! ✨"
            ]
        elif 'need' in query or 'want' in query:
            intros = [
                f"Perfect! I found exactly what you need - {count} {category_found} products! 🎯",
                f"You're in luck! Here are {count} {category_found} items you'll love! 💫",
                f"Got you covered! {count} {category_found} options perfect for you! ⭐"
            ]
        else:
            intros = [
                f"Awesome! 🎉 Discovered {count} amazing {category_found} products for you!",
                f"Excellent choice! ✨ Here are {count} fantastic {category_found} items!",
                f"Great taste! 🌟 Found {count} {category_found} products you'll absolutely love!",
                f"Nice! 💫 I've got {count} {category_found} options that are perfect!",
                f"Fantastic! 🎊 Here are {count} {category_found} products worth checking out!"
            ]
        
        response = {
            'type': 'products',
            'message': random.choice(intros),
            'products': matching_products[:12]
        }
    else:
        # Smart no-results responses with helpful suggestions
        suggestions = []
        if 'phone' in query or 'mobile' in query:
            suggestions = ['Try: "samsung", "iphone", "oneplus", or "budget phone"']
        elif 'laptop' in query or 'computer' in query:
            suggestions = ['Try: "macbook", "dell", "gaming laptop", or "budget laptop"']
        elif any(word in query for word in ['show', 'see', 'find', 'get']):
            suggestions = ['Try categories like: "electronics", "fashion", "kitchen", "sports"']
        
        no_results = [
            f"Hmm, couldn't find '{query}' 🤔 {suggestions[0] if suggestions else 'Try: phone, laptop, shoes, headphones, or tell me what you need!'}\n\nOr ask me for recommendations - I'm great at suggesting products!",
            f"No exact matches for '{query}' 😅 {suggestions[0] if suggestions else 'But I have 150+ items!'}\n\n**Popular categories:**\n📱 Electronics | 👕 Fashion | 🍳 Kitchen | 🏋️ Sports\n\nWhat interests you?",
            f"Oops, '{query}' not found! 🙈 {suggestions[0] if suggestions else 'How about trying: samsung, nike, laptop, coffee, kitchen?'}\n\nOr just ask me 'what do you have' and I'll guide you!"
        ]
        
        response = {
            'type': 'text',
            'message': random.choice(no_results)
        }
    
    return jsonify(response)

def search_products(query):
    """Enhanced product search with fuzzy matching and smart ranking"""
    matching = []
    query_words = query.lower().split()
    
    for product in PRODUCTS:
        score = 0
        name_lower = product['name'].lower()
        category_lower = product['category'].lower()
        desc_lower = product['description'].lower()
        
        # Exact match in name (highest priority)
        if query in name_lower:
            score += 100
        
        # Category match
        if query in category_lower:
            score += 50
        
        # Description match  
        if query in desc_lower:
            score += 30
        
        # Word-by-word matching for multi-word queries
        for word in query_words:
            if len(word) > 2:  # Skip very short words
                if word in name_lower:
                    score += 20
                if word in category_lower:
                    score += 15
                if word in desc_lower:
                    score += 10
        
        # Fuzzy matching for common terms
        synonyms = {
            'phone': ['mobile', 'smartphone', 'iphone', 'samsung', 'galaxy', 'pixel'],
            'laptop': ['notebook', 'computer', 'macbook', 'dell', 'hp', 'lenovo'],
            'headphone': ['earphone', 'airpod', 'earbud', 'audio', 'buds'],
            'watch': ['smartwatch', 'fitness', 'tracker'],
            'shoe': ['sneaker', 'footwear', 'boot', 'sandal'],
            'cloth': ['shirt', 'jean', 'pant', 'dress', 'hoodie', 'jacket'],
            'kitchen': ['cook', 'pan', 'pot', 'cooker', 'fryer', 'mixer'],
            'home': ['furniture', 'chair', 'table', 'bed', 'sofa'],
            'food': ['tea', 'coffee', 'oil', 'rice', 'snack', 'beverage'],
        }
        
        for key, syn_list in synonyms.items():
            if query in key or key in query:
                for syn in syn_list:
                    if syn in name_lower or syn in desc_lower:
                        score += 25
        
        if score > 0:
            matching.append({**product, 'score': score})
    
    # Sort by score (highest first), then by rating
    matching.sort(key=lambda x: (x['score'], x['rating'], -x['price']), reverse=True)
    
    # Remove score from final results
    for item in matching:
        item.pop('score', None)
    
    return matching

def generate_insights(analytics):
    """Generate AI-powered financial insights"""
    insights = {
        'savings_tip': '',
        'warning': '',
        'advice': ''
    }
    
    total = analytics.get('total', 0)
    top_category = analytics.get('top_category', 'None')
    top_amount = analytics.get('top_amount', 0)
    
    if total == 0 or top_category == 'None':
        insights['savings_tip'] = "💡 Start tracking your expenses to unlock AI-powered insights!"
        insights['warning'] = ""
        insights['advice'] = "🚀 Add your first expense to get personalized financial advice!"
        return insights
    
    # Savings tip
    if total > 10000:
        potential_savings = round(total * 0.15, 2)
        insights['savings_tip'] = f"💡 You could save ₹{potential_savings} by reducing expenses by just 15%!"
    elif total > 5000:
        insights['savings_tip'] = "💡 Consider setting a weekly budget to control spending."
    else:
        insights['savings_tip'] = "💡 You're doing great! Keep tracking to maintain control."
    
    # Warning
    if top_amount > total * 0.5:
        insights['warning'] = f"⚠️ {top_category} accounts for over 50% of your spending. Consider reviewing this category."
    elif top_amount > total * 0.3:
        insights['warning'] = f"📊 {top_category} is your highest expense at ₹{top_amount}."
    else:
        insights['warning'] = ""
    
    # Advice based on top category
    advice_map = {
        'Food': "Try meal prepping to reduce food costs by up to 30%.",
        'Shopping': "Wait 24 hours before making non-essential purchases.",
        'Transportation': "Consider carpooling or public transit to save on fuel.",
        'Entertainment': "Look for free community events or streaming bundles.",
        'Bills': "Review subscriptions and cancel unused services.",
        'Health': "Check if your insurance covers preventive care.",
        'Education': "Explore free online courses and library resources.",
        'Other': "Categorize your expenses for better insights."
    }
    
    insights['advice'] = f"💰 Smart Tip: {advice_map.get(top_category, 'Track expenses regularly for better financial health.')}"
    
    return insights

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
