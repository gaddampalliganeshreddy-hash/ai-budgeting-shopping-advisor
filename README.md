# 🎯 AI Budgeting & Shopping Advisor

A modern, production-quality web application for expense tracking and AI-powered shopping assistance. Built with Flask, featuring a premium SaaS dashboard UI with glassmorphism effects, smooth animations, and responsive design.

## ✨ Features

### 🔐 Authentication
- Secure user registration and login
- Password hashing with Werkzeug
- Session-based authentication
- Beautiful glassmorphism UI

### 📊 Dashboard
- Real-time expense analytics
- Visual data representation with Chart.js
- AI-powered financial insights
- Quick action cards
- Animated statistics cards

### 💰 Expense Tracker
- Add, edit, and delete expenses
- Category-based organization
- Date-based filtering
- Live expense calculations
- Smart financial advice engine
- Responsive data tables

### 🤖 AI Shopping Assistant
- ChatGPT-style chat interface
- Natural language product search
- Product recommendations
- Price sorting (lowest to highest)
- Product cards with ratings
- Real-time chat responses

### 🎨 UI Features
- Modern glassmorphism design
- Gradient backgrounds
- Smooth page transitions
- Hover effects and animations
- Dark/Light mode toggle
- Toast notifications
- Loading spinners
- Mobile-responsive design
- FontAwesome icons

## 🛠️ Tech Stack

### Backend
- **Python 3.8+**
- **Flask 3.0.0** - Web framework
- **SQLite** - Database
- **Werkzeug** - Security utilities

### Frontend
- **HTML5** - Structure
- **Bootstrap 5** - UI framework
- **CSS3** - Custom styling
- **JavaScript (ES6+)** - Interactivity
- **Chart.js** - Data visualization
- **FontAwesome** - Icons

## 📁 Project Structure

```
ai-budgeting-advisor/
├── app.py                  # Main Flask application
├── database.py             # Database operations
├── requirements.txt        # Python dependencies
├── README.md              # Project documentation
├── budgeting_app.db       # SQLite database (auto-generated)
├── static/
│   ├── css/
│   │   └── style.css      # Custom styles
│   └── js/
│       └── main.js        # JavaScript functionality
└── templates/
    ├── base.html          # Base template
    ├── login.html         # Login page
    ├── signup.html        # Registration page
    ├── dashboard.html     # Main dashboard
    ├── expenses.html      # Expense tracker
    └── chat.html          # AI shopping assistant
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Clone or Download
```bash
# If you have the project folder, navigate to it
cd ai-budgeting-advisor
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Initialize Database
```bash
python database.py
```

This will create the `budgeting_app.db` file with the required tables.

### Step 5: Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## 📱 Usage

### 1. Create an Account
- Navigate to `http://localhost:5000`
- Click on "Sign Up"
- Enter username, email, and password
- Click "Create Account"

### 2. Login
- Use your email and password to login
- You'll be redirected to the dashboard

### 3. Dashboard
- View your expense analytics
- See AI-powered insights
- Access quick actions

### 4. Track Expenses
- Click "Expenses" in navigation
- Fill in expense details:
  - Title (e.g., "Lunch at Restaurant")
  - Category (Food, Shopping, etc.)
  - Amount in ₹ (Indian Rupees)
  - Date
- Click "Add" button
- Edit or delete expenses using action buttons

### 5. AI Shopping Assistant
- Click "AI Shopping" in navigation
- Type product queries in natural language
  - Examples: "headphones", "kitchen items", "sports equipment"
- View product recommendations with:
  - Product name and description
  - Price in ₹
  - Ratings
  - Category
- Products are sorted by price (lowest first)

## 🎨 UI Features

### Glassmorphism Cards
- Translucent backgrounds
- Backdrop blur effects
- Subtle borders

### Animations
- Slide-in effects on page load
- Smooth hover transitions
- Typing indicator in chat
- Loading spinners

### Color Scheme
- Primary: Purple gradient (#667eea → #764ba2)
- Secondary: Pink gradient (#f093fb → #f5576c)
- Success: Blue gradient (#4facfe → #00f2fe)

### Dark Mode
- Toggle in user menu
- Persists across sessions
- Smooth theme transitions

## 💾 Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Expenses Table
```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    date TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```

## 📊 Expense Categories

- 🍔 **Food & Dining** - Restaurants, groceries, food delivery
- 🛍️ **Shopping** - Clothing, electronics, online shopping
- 🚗 **Transportation** - Fuel, public transit, ride-sharing
- 🎬 **Entertainment** - Movies, games, subscriptions
- 📄 **Bills & Utilities** - Electricity, water, internet
- 💪 **Health & Fitness** - Gym, medicines, healthcare
- 📚 **Education** - Courses, books, tuition
- 📦 **Other** - Miscellaneous expenses

## 🤖 AI Insights Engine

The app automatically analyzes your expenses and provides:

1. **Savings Tips**
   - Calculated based on total spending
   - Personalized recommendations

2. **Spending Warnings**
   - Alerts when a category exceeds 50% of total
   - Category-specific insights

3. **Smart Advice**
   - Category-based financial tips
   - Actionable suggestions

## 🛒 Product Database

25+ Indian products across categories:
- Electronics (headphones, smartwatches, power banks)
- Kitchen (cookware, appliances)
- Sports (yoga mats, resistance bands)
- Home (flasks, diffusers, bedding)
- Food (tea, protein, cooking oil)

All prices in Indian Rupees (₹)

## 🔒 Security Features

- Password hashing using Werkzeug
- Session-based authentication
- SQL injection prevention
- Secure cookie handling
- CSRF protection via Flask

## 📱 Mobile Responsive

- Optimized for all screen sizes
- Touch-friendly interface
- Adaptive layouts
- Mobile-first design

## 🎯 Performance

- Optimized CSS and JavaScript
- Minimal dependencies
- Fast page loads
- Smooth animations (60fps)

## 🐛 Troubleshooting

### Database Not Found
```bash
python database.py
```

### Port Already in Use
```python
# Edit app.py, change port:
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Module Not Found
```bash
pip install -r requirements.txt
```

## 📝 Environment Variables (Optional)

Create a `.env` file for production:
```
FLASK_APP=app.py
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///budgeting_app.db
```

## 🚀 Deployment

### For Production:
1. Set `debug=False` in app.py
2. Use a production WSGI server (gunicorn, waitress)
3. Set up proper SECRET_KEY
4. Use PostgreSQL instead of SQLite
5. Enable HTTPS

## 📄 License

This project is provided as-is for educational and portfolio purposes.

## 👨‍💻 Developer Notes

- Built with modern web standards
- Follows Flask best practices
- Clean, commented code
- Modular structure
- Easy to extend and customize

## 🎓 Learning Resources

This project demonstrates:
- Flask web development
- SQLite database operations
- RESTful API design
- Modern CSS techniques
- JavaScript ES6+ features
- Responsive web design
- UI/UX best practices

## ⚡ Quick Start Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python database.py

# Run application
python app.py

# Access application
# Open browser: http://localhost:5000
```

## 🎉 Enjoy!

You now have a fully functional AI Budgeting & Shopping Advisor application with a modern, premium UI!

For questions or issues, review the code comments or check the troubleshooting section.

---

**Built with ❤️ using Flask, Bootstrap, and modern web technologies**
