# 📊 Customer Churn Prediction & Retention Dashboard

A complete machine learning application built with Streamlit for predicting customer churn and providing retention insights.

## 🚀 Features

### 1. Data Management
- Upload your own CSV files with customer data
- Generate sample data with realistic customer profiles
- Automatic data validation and preprocessing

### 2. Interactive Analytics Dashboard
- **Data Overview**: View dataset statistics and key metrics
- **Churn Analysis**: Visual insights including:
  - Churn distribution pie chart
  - Churn rate by contract type
  - Tenure vs churn comparison
  - Monthly charges distribution by churn status

### 3. Machine Learning Model
- Random Forest Classifier for churn prediction
- Automatic feature encoding and preprocessing
- Model performance metrics:
  - Accuracy score
  - Confusion matrix
  - ROC curve with AUC score
  - Feature importance analysis
  - Detailed classification report

### 4. Real-time Predictions
- Interactive form to input customer details
- Instant churn probability prediction
- Risk assessment (High/Low churn risk)
- Actionable retention recommendations

## 📦 Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
streamlit run app.py
```

3. Open your browser to: `http://localhost:8501`

## 🎯 How to Use

### Option 1: Use Sample Data
1. Select "Use Sample Data" in the sidebar
2. Adjust the number of samples (100-5000)
3. Explore the generated dataset

### Option 2: Upload Your Own Data
1. Select "Upload CSV" in the sidebar
2. Upload a CSV file with customer information
3. Required columns for full functionality:
   - `Churn` (0 or 1)
   - `Tenure` (months)
   - `MonthlyCharges`
   - `Contract`
   - Other customer attributes

## 📊 Dashboard Tabs

### 1. Data Overview
- Preview first 10 rows
- Key metrics: Total customers, churn rate, feature count
- Statistical summary of all features

### 2. Analytics
- Visual analysis of churn patterns
- Contract type impact on churn
- Tenure and charges distribution
- Interactive charts and graphs

### 3. ML Model
- Train Random Forest model with one click
- View model performance metrics
- Analyze feature importance
- Examine ROC curve and confusion matrix

### 4. Predictions
- Enter customer details in the form
- Get instant churn probability
- Receive personalized retention recommendations
- Visual probability gauge

## 🔧 Technical Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Machine Learning**: Scikit-learn (Random Forest)
- **Visualization**: Matplotlib, Seaborn

## 📈 Sample Data Features

The generated sample data includes:
- Customer demographics (Age, Gender)
- Service details (Tenure, Contract type)
- Billing information (Monthly/Total charges)
- Service features (Internet, Tech support)
- Churn status (target variable)

## 🎨 Key Insights

The dashboard helps identify:
- High-risk customer segments
- Impact of contract types on retention
- Correlation between tenure and churn
- Pricing effects on customer loyalty
- Most important features for churn prediction

## 🔮 Prediction Recommendations

Based on churn risk, the system provides:

**High Risk Customers:**
- Offer retention discounts
- Schedule customer success calls
- Provide service upgrade options

**Low Risk Customers:**
- Continue regular engagement
- Consider upsell opportunities

## 📝 Notes

- The model uses Random Forest with 100 estimators
- 80/20 train-test split for model validation
- Automatic encoding of categorical variables
- Session state management for model persistence

## 🚀 Running the App

The application is currently running at:
- **Local URL**: http://localhost:8501
- **Network URL**: http://192.168.1.59:8501

Enjoy exploring customer churn patterns and building retention strategies! 🎉
