# ⚙️ Configuration Guide

## 🔧 What You Need to Configure

This document lists all the settings and credentials you need to customize before deploying to production.

---

## 📝 Default Demo Credentials

### ⚠️ IMPORTANT: Change These Before Production!

The application comes with default demo accounts. **You MUST change these passwords before deploying to production.**

### Current Demo Accounts

#### Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Action Required**: ✅ Change password in database or create new admin

#### Support Agent Account
- **Username**: `support`
- **Password**: `support123`
- **Action Required**: ✅ Change password or create new agents

#### Customer Account
- **Username**: `customer`
- **Password**: `customer123`
- **Action Required**: ✅ Delete demo account or change password

### How to Change Passwords

#### Option 1: Through Database (Recommended)
```python
from database import get_database

db = get_database()
# Password will be automatically hashed
db.create_user('newadmin', 'NewSecurePassword123!', 'admin@yourcompany.com', 'Admin Name', 'admin')
```

#### Option 2: Direct Database Update
```sql
-- Connect to database
sqlite3 support_system.db

-- Update password (you need to hash it first)
UPDATE users SET password_hash = '<hashed_password>' WHERE username = 'admin';
```

---

## 🌐 Deployment Configuration

### 1. GitHub Repository Settings

**Current Configuration:**
- Repository: `jenish1345/customer-churn-support-system`
- Branch: `main`

**Action Required**: ✅ None (already configured)

### 2. Heroku Deployment (If Using)

**Placeholder to Replace:**
```bash
heroku create your-app-name  # Replace 'your-app-name' with actual name
```

**Example:**
```bash
heroku create mycompany-support-portal
```

### 3. Environment Variables (.env file)

**Create a `.env` file with these variables:**

```env
# ============================================
# DATABASE CONFIGURATION
# ============================================
# For SQLite (Development)
DATABASE_URL=sqlite:///support_system.db

# For PostgreSQL (Production) - CUSTOMIZE THESE
DATABASE_URL=postgresql://username:password@hostname:5432/database_name
# Example: postgresql://admin:SecurePass123@db.example.com:5432/support_db

# ============================================
# SECURITY SETTINGS
# ============================================
# Generate a strong secret key (use: python -c "import secrets; print(secrets.token_hex(32))")
SECRET_KEY=REPLACE_WITH_RANDOM_SECRET_KEY

# Session timeout in minutes
SESSION_TIMEOUT=30

# ============================================
# ADMIN CONFIGURATION
# ============================================
# Your admin email
ADMIN_EMAIL=your-email@yourcompany.com

# Admin name
ADMIN_NAME=Your Name

# ============================================
# EMAIL/SMTP CONFIGURATION (Optional)
# ============================================
# For Gmail
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password

# For SendGrid
# SMTP_SERVER=smtp.sendgrid.net
# SMTP_PORT=587
# SMTP_USERNAME=apikey
# SMTP_PASSWORD=your-sendgrid-api-key

# ============================================
# APPLICATION SETTINGS
# ============================================
# Application name
APP_NAME=Your Company Support Portal

# Company name
COMPANY_NAME=Your Company Name

# Support email
SUPPORT_EMAIL=support@yourcompany.com

# ============================================
# FEATURE FLAGS
# ============================================
ENABLE_EMAIL_NOTIFICATIONS=false
ENABLE_FILE_ATTACHMENTS=false
ENABLE_ANALYTICS=true
```

---

## 📊 Application Customization

### 1. Company Branding

**File**: `support_app.py`

**Lines to Customize:**

```python
# Line ~8: Page title
st.set_page_config(page_title="Your Company Support Portal", layout="wide", page_icon="🎫")

# Line ~XX: Sidebar title
st.title("🎫 Your Company Support")
```

### 2. Email Templates (Future Enhancement)

Create `email_templates/` folder with:
- `welcome.html` - Welcome email
- `ticket_created.html` - Ticket creation confirmation
- `ticket_updated.html` - Ticket status update
- `password_reset.html` - Password reset email

### 3. Categories Customization

**File**: `database.py` (Line ~95)

**Current Categories:**
```python
categories = [
    ('Technical', 'Technical issues and bugs'),
    ('Billing', 'Billing and payment related'),
    ('Account', 'Account management and access'),
    ('Product', 'Product features and requests'),
    ('General', 'General inquiries')
]
```

**Customize to your needs:**
```python
categories = [
    ('IT Support', 'IT and technical support'),
    ('HR', 'Human resources inquiries'),
    ('Finance', 'Financial and accounting'),
    ('Operations', 'Operational issues'),
    ('Other', 'Other requests')
]
```

### 4. SLA Policies

**File**: `database.py` (Line ~105)

**Current SLA:**
```python
sla_policies = [
    ('Low', 48, 168),      # 2 days response, 7 days resolution
    ('Medium', 24, 72),    # 1 day response, 3 days resolution
    ('High', 8, 24),       # 8 hours response, 1 day resolution
    ('Critical', 2, 8)     # 2 hours response, 8 hours resolution
]
```

**Customize to your SLA:**
```python
sla_policies = [
    ('Low', 72, 240),      # 3 days response, 10 days resolution
    ('Medium', 24, 120),   # 1 day response, 5 days resolution
    ('High', 4, 24),       # 4 hours response, 1 day resolution
    ('Critical', 1, 4)     # 1 hour response, 4 hours resolution
]
```

---

## 🔐 Security Configuration

### 1. Password Requirements

**File**: `backend_api.py` (Line ~25)

**Current:**
```python
if len(password) < 6:
    return False, None, "Password must be at least 6 characters"
```

**Recommended for Production:**
```python
import re

def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain lowercase letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain number"
    if not re.search(r'[!@#$%^&*]', password):
        return False, "Password must contain special character"
    return True, "Valid"
```

### 2. Session Configuration

Add to `support_app.py`:
```python
# Session timeout (in seconds)
SESSION_TIMEOUT = 1800  # 30 minutes

# Check session timeout
if 'last_activity' in st.session_state:
    if time.time() - st.session_state.last_activity > SESSION_TIMEOUT:
        st.session_state.logged_in = False
        st.warning("Session expired. Please login again.")
        st.rerun()

st.session_state.last_activity = time.time()
```

---

## 📦 Database Configuration

### Development (SQLite)
**No configuration needed** - automatically creates `support_system.db`

### Production (PostgreSQL)

1. **Install PostgreSQL driver:**
```bash
pip install psycopg2-binary
```

2. **Update `database.py`:**
```python
import os
import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection(self):
    if os.getenv('DATABASE_URL'):
        # PostgreSQL
        return psycopg2.connect(
            os.getenv('DATABASE_URL'),
            cursor_factory=RealDictCursor
        )
    else:
        # SQLite (fallback)
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
```

3. **Set environment variable:**
```bash
export DATABASE_URL="postgresql://user:pass@host:5432/dbname"
```

---

## 🎨 UI Customization

### Color Scheme

**File**: `support_app.py`

Add custom CSS:
```python
st.markdown("""
<style>
    .stApp {
        background-color: #f0f2f6;
    }
    .css-1d391kg {
        background-color: #ffffff;
    }
    /* Add your custom styles */
</style>
""", unsafe_allow_html=True)
```

### Logo

Add your company logo:
```python
from PIL import Image

logo = Image.open('assets/logo.png')
st.sidebar.image(logo, width=200)
```

---

## ✅ Pre-Deployment Checklist

Before deploying to production, ensure you have:

- [ ] Changed all default passwords
- [ ] Set up environment variables (.env file)
- [ ] Configured database (PostgreSQL for production)
- [ ] Updated company name and branding
- [ ] Customized categories and SLA policies
- [ ] Set up SMTP for email notifications (if needed)
- [ ] Configured SSL/HTTPS
- [ ] Set up database backups
- [ ] Tested all functionality
- [ ] Reviewed security settings
- [ ] Set up monitoring and logging
- [ ] Created admin documentation
- [ ] Trained support staff

---

## 🆘 Need Help?

If you need assistance with configuration:

1. Check the documentation files:
   - `README.md` - Churn prediction app
   - `SUPPORT_README.md` - Support portal
   - `DEPLOYMENT.md` - Deployment guide
   - `QUICK_START.md` - Quick start guide

2. Review the code comments in:
   - `database.py` - Database operations
   - `backend_api.py` - Business logic
   - `support_app.py` - Frontend application

3. Open an issue on GitHub:
   - https://github.com/jenish1345/customer-churn-support-system/issues

---

**Remember**: Never commit sensitive credentials to Git! Always use environment variables or secure secret management systems.
