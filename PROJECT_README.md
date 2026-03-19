# 🚀 Complete Business Intelligence Suite

This repository contains two powerful web applications built with Streamlit:

## 📊 1. Customer Churn Prediction Dashboard
A machine learning-powered analytics dashboard for predicting customer churn and retention strategies.

### Features
- Interactive data visualization
- ML model training (Random Forest)
- Real-time churn predictions
- Retention recommendations
- Sample data generation

### Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```

📖 [Full Documentation](README.md)

---

## 🎫 2. Company Support Portal (Database-Backed)
A complete support ticket management system with SQLite database backend.

### Features
- Multi-role authentication (Admin, Agent, Customer)
- Ticket creation and management
- Real-time commenting system
- Status tracking and assignment
- Analytics dashboard
- Agent performance metrics
- Complete audit trail

### Quick Start
```bash
pip install -r support_requirements.txt
streamlit run support_app.py
```

📖 [Full Documentation](SUPPORT_README.md)
📖 [Quick Start Guide](QUICK_START.md)

---

## 🏗️ Project Structure

```
.
├── app.py                      # Churn prediction dashboard
├── requirements.txt            # Churn app dependencies
├── README.md                   # Churn app documentation
│
├── support_app.py              # Support portal frontend
├── backend_api.py              # Business logic layer
├── database.py                 # Database operations
├── support_requirements.txt    # Support app dependencies
├── SUPPORT_README.md           # Support portal documentation
├── QUICK_START.md              # Quick start guide
│
└── .gitignore                  # Git ignore rules
```

---

## 🔧 Technology Stack

### Churn Prediction App
- **Frontend**: Streamlit
- **ML**: Scikit-learn (Random Forest)
- **Data**: Pandas, NumPy
- **Visualization**: Matplotlib, Seaborn

### Support Portal
- **Frontend**: Streamlit
- **Backend**: Python API Layer
- **Database**: SQLite3
- **Data**: Pandas, NumPy

---

## 📦 Installation

### Prerequisites
- Python 3.7+
- pip

### Install All Dependencies
```bash
# For churn prediction
pip install -r requirements.txt

# For support portal
pip install -r support_requirements.txt
```

---

## 🚀 Running the Applications

### Churn Prediction Dashboard
```bash
streamlit run app.py
```
Access at: http://localhost:8501

### Support Portal
```bash
streamlit run support_app.py
```
Access at: http://localhost:8501

**Note**: Run one app at a time or use different ports:
```bash
streamlit run support_app.py --server.port 8502
```

---

## 👥 Default Accounts (Support Portal)

### Admin
- Username: `admin`
- Password: `admin123`

### Support Agent
- Username: `support`
- Password: `support123`

### Customer
- Username: `customer`
- Password: `customer123`

---

## 🎯 Use Cases

### Churn Prediction Dashboard
- Customer retention analysis
- Predictive analytics
- Business intelligence
- Marketing strategy optimization

### Support Portal
- Customer support management
- IT help desk
- Internal ticketing system
- Service request tracking

---

## 🔐 Security Notes

⚠️ **Important**: These applications use simplified authentication for demonstration purposes.

For production deployment:
- Implement proper password hashing (bcrypt/argon2)
- Use environment variables for secrets
- Add HTTPS/SSL encryption
- Implement rate limiting
- Add input validation
- Use production-grade database (PostgreSQL/MySQL)
- Add session management with tokens
- Implement RBAC (Role-Based Access Control)

---

## 📊 Database Schema (Support Portal)

### Tables
- **users**: User accounts and authentication
- **tickets**: Support tickets
- **comments**: Ticket comments
- **ticket_history**: Audit trail
- **attachments**: File attachments (structure ready)
- **categories**: Dynamic categories
- **sla_policies**: Service level agreements

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## 📝 License

This project is open source and available for educational and commercial use.

---

## 🐛 Known Issues

- Database resets on application restart (session-based in demo)
- File attachments not yet implemented
- Email notifications not configured

---

## 🔮 Future Enhancements

### Churn Prediction
- [ ] Deep learning models
- [ ] Real-time data integration
- [ ] Advanced feature engineering
- [ ] A/B testing framework

### Support Portal
- [ ] Email notifications
- [ ] File attachments
- [ ] Knowledge base
- [ ] Live chat integration
- [ ] Mobile app
- [ ] REST API
- [ ] Advanced reporting
- [ ] SLA monitoring

---

## 📞 Support

For issues, questions, or contributions, please open an issue on GitHub.

---

## 🎉 Acknowledgments

Built with:
- [Streamlit](https://streamlit.io/)
- [Scikit-learn](https://scikit-learn.org/)
- [Pandas](https://pandas.pydata.org/)
- [SQLite](https://www.sqlite.org/)

---

**Made with ❤️ for business intelligence and customer support**
