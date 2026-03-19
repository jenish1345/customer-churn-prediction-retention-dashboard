import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_curve, auc
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="Customer Churn Prediction Dashboard", layout="wide")

# Generate sample data function
def generate_sample_data(n_samples=1000):
    np.random.seed(42)
    data = {
        'CustomerID': range(1, n_samples + 1),
        'Age': np.random.randint(18, 70, n_samples),
        'Gender': np.random.choice(['Male', 'Female'], n_samples),
        'Tenure': np.random.randint(1, 72, n_samples),
        'MonthlyCharges': np.random.uniform(20, 120, n_samples),
        'TotalCharges': np.random.uniform(100, 8000, n_samples),
        'Contract': np.random.choice(['Month-to-month', 'One year', 'Two year'], n_samples),
        'PaymentMethod': np.random.choice(['Electronic check', 'Mailed check', 'Bank transfer', 'Credit card'], n_samples),
        'InternetService': np.random.choice(['DSL', 'Fiber optic', 'No'], n_samples),
        'OnlineSecurity': np.random.choice(['Yes', 'No', 'No internet service'], n_samples),
        'TechSupport': np.random.choice(['Yes', 'No', 'No internet service'], n_samples),
    }
    df = pd.DataFrame(data)
    # Create churn based on features
    churn_prob = (
        (df['Tenure'] < 12) * 0.3 +
        (df['Contract'] == 'Month-to-month') * 0.25 +
        (df['MonthlyCharges'] > 80) * 0.2 +
        (df['TechSupport'] == 'No') * 0.15 +
        np.random.uniform(0, 0.1, n_samples)
    )
    df['Churn'] = (churn_prob > 0.5).astype(int)
    return df

st.title("📊 Customer Churn Prediction & Retention Dashboard")

# Sidebar
st.sidebar.header("⚙️ Configuration")
data_option = st.sidebar.radio("Data Source", ["Upload CSV", "Use Sample Data"])

df = None
if data_option == "Upload CSV":
    uploaded_file = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success("✅ File uploaded successfully!")
else:
    n_samples = st.sidebar.slider("Number of samples", 100, 5000, 1000)
    df = generate_sample_data(n_samples)
    st.success(f"✅ Generated {n_samples} sample records!")

if df is not None:
    # Tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["📄 Data Overview", "📈 Analytics", "🤖 ML Model", "🔮 Predictions"])
    
    with tab1:
        st.subheader("Dataset Preview")
        st.dataframe(df.head(10))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Customers", len(df))
        with col2:
            if 'Churn' in df.columns:
                churn_rate = (df['Churn'].sum() / len(df)) * 100
                st.metric("Churn Rate", f"{churn_rate:.1f}%")
        with col3:
            st.metric("Features", len(df.columns))
        
        st.subheader("Dataset Summary")
        st.write(df.describe())
    
    with tab2:
        st.subheader("Churn Analysis")
        
        if 'Churn' in df.columns:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Churn Distribution**")
                fig, ax = plt.subplots(figsize=(6, 4))
                churn_counts = df['Churn'].value_counts()
                colors = ['#2ecc71', '#e74c3c']
                ax.pie(churn_counts.values, labels=['Retained', 'Churned'], autopct='%1.1f%%', colors=colors, startangle=90)
                ax.set_title('Customer Churn Distribution')
                st.pyplot(fig)
            
            with col2:
                st.write("**Churn by Contract Type**")
                if 'Contract' in df.columns:
                    fig, ax = plt.subplots(figsize=(6, 4))
                    contract_churn = df.groupby('Contract')['Churn'].mean() * 100
                    contract_churn.plot(kind='bar', ax=ax, color='#3498db')
                    ax.set_ylabel('Churn Rate (%)')
                    ax.set_title('Churn Rate by Contract Type')
                    plt.xticks(rotation=45)
                    st.pyplot(fig)
            
            if 'Tenure' in df.columns:
                st.write("**Tenure vs Churn**")
                fig, ax = plt.subplots(figsize=(10, 4))
                sns.boxplot(x='Churn', y='Tenure', data=df, palette="Set2", ax=ax)
                ax.set_xticklabels(['Retained', 'Churned'])
                ax.set_title('Customer Tenure by Churn Status')
                st.pyplot(fig)
            
            if 'MonthlyCharges' in df.columns:
                st.write("**Monthly Charges Distribution**")
                fig, ax = plt.subplots(figsize=(10, 4))
                df[df['Churn']==0]['MonthlyCharges'].hist(bins=30, alpha=0.5, label='Retained', ax=ax, color='green')
                df[df['Churn']==1]['MonthlyCharges'].hist(bins=30, alpha=0.5, label='Churned', ax=ax, color='red')
                ax.set_xlabel('Monthly Charges')
                ax.set_ylabel('Frequency')
                ax.set_title('Monthly Charges Distribution by Churn Status')
                ax.legend()
                st.pyplot(fig)
    
    with tab3:
        st.subheader("Machine Learning Model Training")
        
        if 'Churn' in df.columns:
            if st.button("🚀 Train Model"):
                with st.spinner("Training model..."):
                    # Prepare data
                    df_model = df.copy()
                    
                    # Encode categorical variables
                    le = LabelEncoder()
                    categorical_cols = df_model.select_dtypes(include=['object']).columns
                    for col in categorical_cols:
                        if col != 'CustomerID':
                            df_model[col] = le.fit_transform(df_model[col].astype(str))
                    
                    # Drop CustomerID if exists
                    if 'CustomerID' in df_model.columns:
                        df_model = df_model.drop('CustomerID', axis=1)
                    
                    # Split features and target
                    X = df_model.drop('Churn', axis=1)
                    y = df_model['Churn']
                    
                    # Train-test split
                    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                    
                    # Train model
                    model = RandomForestClassifier(n_estimators=100, random_state=42)
                    model.fit(X_train, y_train)
                    
                    # Predictions
                    y_pred = model.predict(X_test)
                    y_pred_proba = model.predict_proba(X_test)[:, 1]
                    
                    # Store in session state
                    st.session_state['model'] = model
                    st.session_state['X_train'] = X_train
                    st.session_state['feature_names'] = X.columns.tolist()
                    
                    st.success("✅ Model trained successfully!")
                    
                    # Display metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Accuracy", f"{accuracy_score(y_test, y_pred):.2%}")
                    with col2:
                        st.metric("Test Samples", len(y_test))
                    with col3:
                        st.metric("Features Used", len(X.columns))
                    
                    # Confusion Matrix
                    st.write("**Confusion Matrix**")
                    fig, ax = plt.subplots(figsize=(6, 4))
                    cm = confusion_matrix(y_test, y_pred)
                    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)
                    ax.set_xlabel('Predicted')
                    ax.set_ylabel('Actual')
                    ax.set_title('Confusion Matrix')
                    st.pyplot(fig)
                    
                    # Feature Importance
                    st.write("**Feature Importance**")
                    fig, ax = plt.subplots(figsize=(10, 6))
                    feature_imp = pd.DataFrame({
                        'feature': X.columns,
                        'importance': model.feature_importances_
                    }).sort_values('importance', ascending=False).head(10)
                    sns.barplot(data=feature_imp, x='importance', y='feature', ax=ax, palette='viridis')
                    ax.set_title('Top 10 Feature Importance')
                    st.pyplot(fig)
                    
                    # ROC Curve
                    st.write("**ROC Curve**")
                    fig, ax = plt.subplots(figsize=(8, 6))
                    fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
                    roc_auc = auc(fpr, tpr)
                    ax.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.2f})')
                    ax.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
                    ax.set_xlabel('False Positive Rate')
                    ax.set_ylabel('True Positive Rate')
                    ax.set_title('Receiver Operating Characteristic (ROC) Curve')
                    ax.legend(loc="lower right")
                    st.pyplot(fig)
                    
                    # Classification Report
                    st.write("**Classification Report**")
                    report = classification_report(y_test, y_pred, output_dict=True)
                    st.dataframe(pd.DataFrame(report).transpose())
        else:
            st.warning("⚠️ 'Churn' column not found in the dataset.")
    
    with tab4:
        st.subheader("Predict Customer Churn")
        
        if 'model' in st.session_state:
            st.write("Enter customer details to predict churn probability:")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                age = st.number_input("Age", 18, 100, 35)
                tenure = st.number_input("Tenure (months)", 0, 72, 12)
                monthly_charges = st.number_input("Monthly Charges ($)", 0.0, 200.0, 50.0)
            
            with col2:
                gender = st.selectbox("Gender", ["Male", "Female"])
                contract = st.selectbox("Contract", ["Month-to-month", "One year", "Two year"])
                internet = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"])
            
            with col3:
                total_charges = st.number_input("Total Charges ($)", 0.0, 10000.0, 500.0)
                payment = st.selectbox("Payment Method", ["Electronic check", "Mailed check", "Bank transfer", "Credit card"])
                tech_support = st.selectbox("Tech Support", ["Yes", "No", "No internet service"])
            
            if st.button("🔮 Predict Churn"):
                # Create input dataframe
                input_data = pd.DataFrame({
                    'Age': [age],
                    'Gender': [gender],
                    'Tenure': [tenure],
                    'MonthlyCharges': [monthly_charges],
                    'TotalCharges': [total_charges],
                    'Contract': [contract],
                    'PaymentMethod': [payment],
                    'InternetService': [internet],
                    'OnlineSecurity': ['No'],
                    'TechSupport': [tech_support]
                })
                
                # Encode categorical variables
                le = LabelEncoder()
                for col in input_data.select_dtypes(include=['object']).columns:
                    input_data[col] = le.fit_transform(input_data[col].astype(str))
                
                # Make prediction
                model = st.session_state['model']
                prediction = model.predict(input_data)[0]
                prediction_proba = model.predict_proba(input_data)[0]
                
                # Display result
                st.write("---")
                if prediction == 1:
                    st.error(f"⚠️ **High Churn Risk** - Probability: {prediction_proba[1]:.1%}")
                    st.write("**Recommended Actions:**")
                    st.write("- Offer retention discount or loyalty program")
                    st.write("- Schedule customer success call")
                    st.write("- Provide personalized service upgrade options")
                else:
                    st.success(f"✅ **Low Churn Risk** - Probability: {prediction_proba[1]:.1%}")
                    st.write("**Recommended Actions:**")
                    st.write("- Continue regular engagement")
                    st.write("- Consider upsell opportunities")
                
                # Probability gauge
                fig, ax = plt.subplots(figsize=(8, 2))
                ax.barh(['Churn Probability'], [prediction_proba[1]], color='red' if prediction == 1 else 'green')
                ax.set_xlim(0, 1)
                ax.set_xlabel('Probability')
                st.pyplot(fig)
        else:
            st.info("👈 Please train the model first in the 'ML Model' tab.")

else:
    st.info("👆 Select a data source from the sidebar to get started.")
