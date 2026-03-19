# 🚀 Deployment Guide

## GitHub Repository Setup

### Repository Name
`customer-churn-support-system`

### Repository URL
https://github.com/jenish1345/customer-churn-support-system

---

## 📦 Local Setup

### 1. Clone the Repository
```bash
git clone https://github.com/jenish1345/customer-churn-support-system.git
cd customer-churn-support-system
```

### 2. Install Dependencies

#### For Churn Prediction App
```bash
pip install -r requirements.txt
```

#### For Support Portal
```bash
pip install -r support_requirements.txt
```

### 3. Run Applications

#### Churn Prediction Dashboard
```bash
streamlit run app.py
```
Access at: http://localhost:8501

#### Support Portal
```bash
streamlit run support_app.py
```
Access at: http://localhost:8501

---

## ☁️ Cloud Deployment Options

### Option 1: Streamlit Cloud (Recommended)

1. **Sign up** at https://streamlit.io/cloud
2. **Connect** your GitHub account
3. **Deploy** from repository:
   - Repository: `jenish1345/customer-churn-support-system`
   - Branch: `main`
   - Main file: `app.py` or `support_app.py`

**Advantages:**
- Free hosting
- Automatic deployments on git push
- Built-in SSL
- Easy to manage

### Option 2: Heroku

1. **Create** `Procfile`:
```
web: streamlit run app.py --server.port=$PORT
```

2. **Deploy**:
```bash
# Replace 'your-app-name' with your desired app name
heroku create your-app-name
git push heroku main
```

### Option 3: AWS EC2

1. **Launch** EC2 instance (Ubuntu)
2. **Install** dependencies:
```bash
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt
```

3. **Run** with screen/tmux:
```bash
screen -S streamlit
streamlit run app.py --server.port 8501
```

4. **Configure** security group to allow port 8501

### Option 4: Docker

1. **Create** `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py"]
```

2. **Build and run**:
```bash
docker build -t churn-app .
docker run -p 8501:8501 churn-app
```

---

## 🔐 Production Configuration

### Environment Variables

Create `.env` file (customize with your actual credentials):
```env
# Database Configuration
DATABASE_URL=postgresql://user:pass@host:5432/dbname

# Security
SECRET_KEY=your-secret-key-here  # Generate a strong random key

# Admin Configuration
ADMIN_EMAIL=admin@company.com  # Your admin email

# Email/SMTP Configuration (for notifications)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com  # Your email
SMTP_PASSWORD=your-app-password     # Your email app password
```

**Note**: Replace all placeholder values with your actual credentials before deployment.

### Database Migration (Production)

Replace SQLite with PostgreSQL:

1. **Install** psycopg2:
```bash
pip install psycopg2-binary
```

2. **Update** `database.py`:
```python
import psycopg2
from psycopg2.extras import RealDictCursor

def get_connection():
    return psycopg2.connect(
        os.getenv('DATABASE_URL'),
        cursor_factory=RealDictCursor
    )
```

---

## 📊 Monitoring & Logging

### Application Logs
```bash
# View logs
streamlit run app.py --logger.level=debug

# Save logs to file
streamlit run app.py 2>&1 | tee app.log
```

### Database Backup
```bash
# SQLite backup
cp support_system.db support_system_backup_$(date +%Y%m%d).db

# PostgreSQL backup
pg_dump dbname > backup_$(date +%Y%m%d).sql
```

---

## 🔒 Security Checklist

- [ ] Change default passwords
- [ ] Enable HTTPS/SSL
- [ ] Set up firewall rules
- [ ] Implement rate limiting
- [ ] Add input validation
- [ ] Enable database encryption
- [ ] Set up regular backups
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Implement session timeout
- [ ] Add audit logging
- [ ] Set up monitoring alerts

---

## 📈 Performance Optimization

### Caching
```python
import streamlit as st

@st.cache_data
def load_data():
    return pd.read_csv('data.csv')

@st.cache_resource
def load_model():
    return joblib.load('model.pkl')
```

### Database Indexing
```sql
CREATE INDEX idx_tickets_status ON tickets(status);
CREATE INDEX idx_tickets_created_by ON tickets(created_by);
CREATE INDEX idx_tickets_assigned_to ON tickets(assigned_to);
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find process using port 8501
lsof -i :8501

# Kill process
kill -9 <PID>
```

### Database Locked
```bash
# Check for lock file
rm support_system.db-journal

# Restart application
```

### Memory Issues
```bash
# Increase memory limit
streamlit run app.py --server.maxUploadSize=200
```

---

## 📞 Support

For deployment issues:
- Check logs: `~/.streamlit/logs/`
- GitHub Issues: https://github.com/jenish1345/customer-churn-support-system/issues
- Streamlit Docs: https://docs.streamlit.io/

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:
```yaml
name: Deploy to Streamlit Cloud

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          python -m pytest tests/
```

---

**Happy Deploying! 🚀**
