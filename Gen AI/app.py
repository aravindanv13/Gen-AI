import os
import streamlit as st
import google.generativeai as genai
import pandas as pd
import numpy as np
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Gemini API
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.error("API key not found. Please set GEMINI_API_KEY in your .env file.")
    st.stop()

genai.configure(api_key=API_KEY)

# Initialize the model
model = genai.GenerativeModel('gemini-1.5-flash')

# Set page configuration
st.set_page_config(
    page_title="Personal Finance Chatbot",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for light mode only
st.markdown("""
<style>
    /* Main layout styling */
    .main-header {
        font-size: 2.5rem;
        color: #1e3a8a;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: 700;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #4b5563;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    
    /* Chat container styling */
    .chat-container {
        height: 500px;
        overflow-y: auto;
        border: 1px solid #d1d5db;
        border-radius: 0.75rem;
        padding: 1.5rem;
        background-color: #f9fafb;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    /* Message styling */
    .user-message {
        background-color: #dbeafe;
        padding: 1rem 1.25rem;
        border-radius: 0.75rem;
        margin-bottom: 1.25rem;
        max-width: 80%;
        margin-left: auto;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    .bot-message {
        background-color: #f3f4f6;
        padding: 1rem 1.25rem;
        border-radius: 0.75rem;
        margin-bottom: 1.25rem;
        max-width: 80%;
        border-left: 4px solid #9ca3af;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    
    /* Finance card styling */
    .finance-card {
        background-color: white;
        border-radius: 0.75rem;
        padding: 1.75rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        margin-bottom: 1.5rem;
        border: 1px solid #e5e7eb;
    }
    .finance-card h3 {
        color: #1e3a8a;
        margin-bottom: 1rem;
        font-size: 1.25rem;
        font-weight: 600;
        border-bottom: 2px solid #e5e7eb;
        padding-bottom: 0.5rem;
    }
    
    /* Insight card styling */
    .insight-card {
        background-color: #eff6ff;
        border-left: 4px solid #3b82f6;
        padding: 1.25rem;
        margin-top: 1.25rem;
        border-radius: 0 0.75rem 0.75rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    }
    .insight-card h4 {
        color: #1e40af;
        margin-bottom: 0.75rem;
        font-weight: 600;
    }
    
    /* Metrics styling */
    .metric-container {
        background-color: white;
        border-radius: 0.5rem;
        padding: 1rem;
        border: 1px solid #e5e7eb;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1e3a8a;
    }
    .metric-label {
        font-size: 0.875rem;
        color: #6b7280;
        margin-bottom: 0.25rem;
    }
    
    /* Data table styling */
    .dataframe {
        border-radius: 0.5rem;
        overflow: hidden;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    .dataframe thead th {
        background-color: #f3f4f6;
        color: #1e3a8a;
        font-weight: 600;
        border-bottom: 2px solid #e5e7eb;
    }
    .dataframe tbody tr:nth-child(even) {
        background-color: #f9fafb;
    }
    .dataframe tbody tr:hover {
        background-color: #f3f4f6;
    }
    
    /* Chart styling */
    .chart-container {
        background-color: white;
        border-radius: 0.5rem;
        padding: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    /* Sidebar styling */
    .sidebar-header {
        font-size: 1.25rem;
        color: #1e3a8a;
        margin-bottom: 1.5rem;
        font-weight: 600;
        border-bottom: 2px solid #e5e7eb;
        padding-bottom: 0.75rem;
    }
    .expense-category {
        background-color: #f9fafb;
        border-radius: 0.5rem;
        padding: 0.75rem;
        margin-bottom: 0.75rem;
        border: 1px solid #e5e7eb;
    }
    
    /* Button styling */
    .stButton button {
        background-color: #3b82f6;
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton button:hover {
        background-color: #2563eb;
        transform: translateY(-1px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Input styling */
    .stNumberInput input, .stRadio label, .stRadio div {
        font-size: 1rem;
        color: #374151;
    }
    .stNumberInput input {
        border: 1px solid #d1d5db;
        border-radius: 0.375rem;
        padding: 0.5rem 0.75rem;
    }
    
    /* Chat input styling */
    .stChatInput textarea {
        border: 1px solid #d1d5db;
        border-radius: 0.5rem;
        padding: 0.75rem;
        font-size: 1rem;
    }
    
    /* Footer styling */
    .footer {
        text-align: center;
        color: #6b7280;
        margin-top: 2rem;
        padding: 1rem;
        border-top: 1px solid #e5e7eb;
        font-size: 0.875rem;
    }
    
    /* Loading spinner */
    .loading-spinner {
        display: flex;
        justify-content: center;
        align-items: center;
        height: 100px;
    }
    .spinner {
        border: 4px solid #f3f4f6;
        border-top: 4px solid #3b82f6;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
    }
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    /* Info message styling */
    .info-message {
        background-color: #dbeafe;
        border-left: 4px solid #3b82f6;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        color: #1e40af;
    }
    
    /* Success message styling */
    .success-message {
        background-color: #d1fae5;
        border-left: 4px solid #10b981;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        color: #047857;
    }
    
    /* Error message styling */
    .error-message {
        background-color: #fee2e2;
        border-left: 4px solid #ef4444;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.5rem;
        color: #b91c1c;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'user_profile' not in st.session_state:
    st.session_state.user_profile = {"demographic": "student", "income": 0, "expenses": {}}
if 'budget_data' not in st.session_state:
    st.session_state.budget_data = None

# Header
st.markdown("<h1 class='main-header'>💰 Personal Finance Chatbot</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-header'>Your AI-powered financial advisor for savings, taxes, and investments</p>", unsafe_allow_html=True)

# === HELPER FUNCTIONS ===

def handle_chat_input(user_input):
    # Add user message to chat history
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    
    # Generate response from Gemini
    with st.spinner("Generating response..."):
        # Create context based on user profile
        context = f"You are a personal finance advisor. The user is a {st.session_state.user_profile['demographic']} with a monthly income of ₹{st.session_state.user_profile['income']}."
        
        # Add expense context if available
        if any(st.session_state.user_profile['expenses'].values()):
            expenses_text = ", ".join([f"{cat}: ₹{amt}" for cat, amt in st.session_state.user_profile['expenses'].items() if amt > 0])
            context += f" Their expenses include: {expenses_text}."
        
        # Generate response
        try:
            response = model.generate_content(
                f"{context}\n\nUser Question: {user_input}\n\nProvide helpful financial advice tailored to their situation."
            )
            bot_response = response.text
        except Exception as e:
            bot_response = f"Error generating response: {str(e)}"
        
        # Add bot response to chat history
        st.session_state.chat_history.append({"role": "bot", "content": bot_response})
        
        # Update chat display
        st.rerun()

def analyze_budget():
    # Prepare budget data
    income = st.session_state.user_profile["income"]
    expenses = st.session_state.user_profile["expenses"]
    
    # Create DataFrame
    data = {"Category": list(expenses.keys()), "Amount": list(expenses.values())}
    df = pd.DataFrame(data)
    
    # Calculate totals
    total_expenses = df["Amount"].sum()
    savings = income - total_expenses
    savings_rate = (savings / income * 100) if income > 0 else 0
    
    # Store budget data
    st.session_state.budget_data = {
        "income": income,
        "expenses": expenses,
        "total_expenses": total_expenses,
        "savings": savings,
        "savings_rate": savings_rate,
        "df": df
    }
    
    # Get insights from Gemini
    with st.spinner("Analyzing your budget..."):
        expense_summary = ", ".join([f"{cat}: ₹{amt}" for cat, amt in expenses.items() if amt > 0])
        
        prompt = f"""
        Analyze this budget profile:
        - Monthly Income: ₹{income}
        - Monthly Expenses: {expense_summary}
        - Total Expenses: ₹{total_expenses}
        - Savings: ₹{savings} ({savings_rate:.1f}%)
        
        Provide financial insights and recommendations in the following format:
        1. Key Findings (bullet points)
        2. Spending Optimization Suggestions
        3. Savings Enhancement Strategies
        """
        
        try:
            response = model.generate_content(prompt)
            insights = response.text
        except Exception as e:
            insights = f"Error generating insights: {str(e)}"
        
        # Store insights
        st.session_state.budget_data["insights"] = insights
    
    st.rerun()

def display_budget_summary():
    budget = st.session_state.budget_data
    
    # Display key metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Income", f"₹{budget['income']:,.0f}")
    with col2:
        st.metric("Expenses", f"₹{budget['total_expenses']:,.0f}")
    with col3:
        st.metric("Savings", f"₹{budget['savings']:,.0f}", f"{budget['savings_rate']:.1f}%")
    
    # Display expense breakdown
    st.subheader("Expense Breakdown")
    st.bar_chart(budget["df"].set_index("Category")["Amount"])
    
    # Display expense table
    st.dataframe(budget["df"].style.format({"Amount": "₹{0:,.0f}"}))

def display_spending_insights():
    budget = st.session_state.budget_data
    
    st.markdown("<div class='insight-card'><h4>💡 Financial Insights</h4></div>", unsafe_allow_html=True)
    st.markdown(budget["insights"])

def generate_investment_recommendations():
    profile = st.session_state.user_profile
    
    # Get risk tolerance based on demographic
    risk_tolerance = "moderate" if profile["demographic"] == "professional" else "conservative"
    
    # Calculate recommended investment amount
    invest_amount = profile["income"] * 0.2  # 20% of income
    
    # Generate recommendations
    with st.spinner("Generating investment recommendations..."):
        prompt = f"""
        Provide investment recommendations for a {profile['demographic']} with a monthly income of ₹{profile['income']}.
        Risk tolerance: {risk_tolerance}
        Recommended monthly investment: ₹{invest_amount}
        
        Format the response as:
        1. Recommended Investment Allocation (percentage breakdown)
        2. Specific Investment Options
        3. Investment Strategy Tips
        """
        
        try:
            response = model.generate_content(prompt)
            recommendations = response.text
        except Exception as e:
            recommendations = f"Error generating recommendations: {str(e)}"
        
        st.markdown("<div class='insight-card'><h4>📈 Investment Recommendations</h4></div>", unsafe_allow_html=True)
        st.markdown(recommendations)

# === UI COMPONENTS ===

# Sidebar
with st.sidebar:
    st.markdown("<h2 class='sidebar-header'>User Profile</h2>", unsafe_allow_html=True)
    
    # Demographic selection
    demographic = st.radio(
        "Select your demographic:",
        ["Student", "Professional"],
        index=0,
        key="demographic"
    )
    st.session_state.user_profile["demographic"] = demographic.lower()
    
    # Income input
    income = st.number_input("Monthly Income (₹):", min_value=0, value=0, step=1000)
    st.session_state.user_profile["income"] = income
    
    # Expenses input
    st.subheader("Monthly Expenses")
    categories = ["Housing", "Food", "Transport", "Entertainment", "Utilities", "Healthcare", "Education", "Other"]
    expenses = {}
    for category in categories:
        expenses[category] = st.number_input(f"{category} (₹):", min_value=0, value=0, step=100)
    st.session_state.user_profile["expenses"] = expenses
    
    # Budget analysis button
    if st.button("Analyze Budget"):
        analyze_budget()

# Chat interface
st.subheader("💬 Financial Guidance Chat")
chat_container = st.container()

with chat_container:
    # Display chat history
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f"<div class='user-message'><b>You:</b> {message['content']}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='bot-message'><b>FinanceBot:</b> {message['content']}</div>", unsafe_allow_html=True)
    
    # Chat input
    user_input = st.chat_input("Ask about personal finance...")
    if user_input:
        handle_chat_input(user_input)

# Financial Tools Section
st.subheader("🛠️ Financial Tools")

# Budget Summary
st.markdown("<div class='finance-card'><h3>💡 Budget Summary</h3></div>", unsafe_allow_html=True)
if st.session_state.budget_data:
    display_budget_summary()
else:
    st.markdown("<div class='info-message'>Enter your income and expenses in the sidebar to generate a budget summary.</div>", unsafe_allow_html=True)

# Spending Insights
st.markdown("<div class='finance-card'><h3>📊 Spending Insights</h3></div>", unsafe_allow_html=True)
if st.session_state.budget_data:
    display_spending_insights()
else:
    st.markdown("<div class='info-message'>Enter your income and expenses in the sidebar to get spending insights.</div>", unsafe_allow_html=True)

# Investment Recommendations
st.markdown("<div class='finance-card'><h3>📈 Investment Recommendations</h3></div>", unsafe_allow_html=True)
if st.session_state.user_profile["income"] > 0:
    generate_investment_recommendations()
else:
    st.markdown("<div class='info-message'>Enter your income to get personalized investment recommendations.</div>", unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div class='footer'>"
    "Personal Finance Chatbot | Developed for CognitiveX GenAI Hackathon"
    "</div>", unsafe_allow_html=True
)