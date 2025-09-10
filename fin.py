import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import random

# Page configuration
st.set_page_config(
    page_title="AI-Powered Personal Finance Advisor 💰",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    
    .metric-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        margin: 0.5rem 0;
    }
    
    .overspend-alert {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #ff6b6b;
        margin: 1rem 0;
    }
    
    .saving-tip {
        background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #4ECDC4;
        margin: 0.5rem 0;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'expenses' not in st.session_state:
    st.session_state.expenses = []
if 'income' not in st.session_state:
    st.session_state.income = 50000

# Main header
st.markdown('<h1 class="main-header">AI-Powered Personal Finance Advisor 💰</h1>', unsafe_allow_html=True)

# Sidebar for input
with st.sidebar:
    st.header("💸 Add Your Expenses")
    
    # Monthly income
    income = st.number_input("Monthly Income (₹)", 
                            min_value=0, 
                            value=st.session_state.income,
                            step=1000,
                            help="Enter your monthly income")
    st.session_state.income = income
    
    # Expense categories with emojis
    categories = {
        "🍕 Food & Dining": ["Swiggy", "Zomato", "Restaurant", "Groceries", "Cafe"],
        "🚗 Transportation": ["Uber", "Ola", "Petrol", "Metro", "Auto"],
        "🏠 Housing": ["Rent", "Electricity", "Water", "Internet", "Maintenance"],
        "🛒 Shopping": ["Amazon", "Flipkart", "Clothes", "Electronics", "Books"],
        "💊 Healthcare": ["Medicine", "Doctor", "Hospital", "Insurance", "Gym"],
        "🎬 Entertainment": ["Netflix", "Movie", "Gaming", "Concert", "Travel"],
        "📱 Utilities": ["Mobile", "DTH", "Gas", "Other Bills"],
        "💰 Savings & Investment": ["SIP", "FD", "Stocks", "Gold", "Emergency Fund"]
    }
    
    # Expense input form
    with st.form("expense_form"):
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category", list(categories.keys()))
        with col2:
            subcategory = st.selectbox("Type", categories[category])
        
        col3, col4 = st.columns(2)
        with col3:
            amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
        with col4:
            date = st.date_input("Date", value=datetime.now())
        
        description = st.text_input("Description (Optional)")
        
        if st.form_submit_button("Add Expense", use_container_width=True):
            if amount > 0:
                expense = {
                    "category": category,
                    "subcategory": subcategory,
                    "amount": amount,
                    "date": date,
                    "description": description
                }
                st.session_state.expenses.append(expense)
                st.success(f"Added ₹{amount} expense!")
            else:
                st.error("Please enter a valid amount")

# Sample data button
if st.sidebar.button("📊 Load Sample Data", use_container_width=True):
    sample_expenses = [
        {"category": "🍕 Food & Dining", "subcategory": "Swiggy", "amount": 450, "date": datetime.now() - timedelta(days=1), "description": "Dinner order"},
        {"category": "🍕 Food & Dining", "subcategory": "Zomato", "amount": 320, "date": datetime.now() - timedelta(days=2), "description": "Lunch"},
        {"category": "🍕 Food & Dining", "subcategory": "Restaurant", "amount": 850, "date": datetime.now() - timedelta(days=3), "description": "Weekend dining"},
        {"category": "🚗 Transportation", "subcategory": "Uber", "amount": 180, "date": datetime.now() - timedelta(days=1), "description": "Office commute"},
        {"category": "🛒 Shopping", "subcategory": "Amazon", "amount": 1200, "date": datetime.now() - timedelta(days=5), "description": "Electronics"},
        {"category": "🎬 Entertainment", "subcategory": "Netflix", "amount": 649, "date": datetime.now() - timedelta(days=7), "description": "Monthly subscription"},
        {"category": "🏠 Housing", "subcategory": "Rent", "amount": 15000, "date": datetime.now() - timedelta(days=10), "description": "Monthly rent"},
        {"category": "🍕 Food & Dining", "subcategory": "Groceries", "amount": 2500, "date": datetime.now() - timedelta(days=12), "description": "Weekly groceries"},
        {"category": "💊 Healthcare", "subcategory": "Medicine", "amount": 250, "date": datetime.now() - timedelta(days=8), "description": "Pharmacy"},
        {"category": "📱 Utilities", "subcategory": "Mobile", "amount": 399, "date": datetime.now() - timedelta(days=15), "description": "Phone bill"},
    ]
    st.session_state.expenses = sample_expenses
    st.success("Sample data loaded!")

# Clear data button
if st.sidebar.button("🗑️ Clear All Data", use_container_width=True):
    st.session_state.expenses = []
    st.success("All data cleared!")

# Main content
if st.session_state.expenses:
    df = pd.DataFrame(st.session_state.expenses)
    df['date'] = pd.to_datetime(df['date'])
    
    # Key metrics
    total_expenses = df['amount'].sum()
    savings = st.session_state.income - total_expenses
    savings_rate = (savings / st.session_state.income) * 100 if st.session_state.income > 0 else 0
    
    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("💰 Monthly Income", f"₹{st.session_state.income:,.0f}")
    with col2:
        st.metric("💸 Total Expenses", f"₹{total_expenses:,.0f}")
    with col3:
        st.metric("💵 Savings", f"₹{savings:,.0f}", 
                  delta=f"{savings_rate:.1f}% of income")
    with col4:
        avg_daily = total_expenses / 30 if total_expenses > 0 else 0
        st.metric("📊 Daily Average", f"₹{avg_daily:.0f}")
    
    # AI Analysis Section
    st.header("🤖 AI Financial Analysis")
    
    # Category-wise spending
    category_spending = df.groupby('category')['amount'].sum().sort_values(ascending=False)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart for category distribution
        fig_pie = px.pie(
            values=category_spending.values,
            names=category_spending.index,
            title="💰 Spending by Category",
            hole=0.4
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Bar chart for top expenses
        fig_bar = px.bar(
            x=category_spending.values,
            y=category_spending.index,
            orientation='h',
            title="📊 Category-wise Spending",
            labels={'x': 'Amount (₹)', 'y': 'Category'}
        )
        fig_bar.update_layout(height=400)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Daily spending trend
    daily_spending = df.groupby('date')['amount'].sum().reset_index()
    fig_line = px.line(
        daily_spending, 
        x='date', 
        y='amount',
        title="📈 Daily Spending Trend",
        markers=True
    )
    fig_line.update_layout(height=300)
    st.plotly_chart(fig_line, use_container_width=True)
    
    # AI Insights
    st.header("🧠 AI-Powered Insights")
    
    # Overspending analysis
    st.subheader("⚠️ Overspending Alerts")
    
    # Define healthy spending percentages
    healthy_percentages = {
        "🍕 Food & Dining": 25,
        "🚗 Transportation": 15,
        "🏠 Housing": 30,
        "🛒 Shopping": 10,
        "💊 Healthcare": 5,
        "🎬 Entertainment": 5,
        "📱 Utilities": 5,
        "💰 Savings & Investment": 20
    }
    
    overspend_alerts = []
    
    for category, amount in category_spending.items():
        percentage = (amount / st.session_state.income) * 100
        healthy_limit = healthy_percentages.get(category, 10)
        
        if percentage > healthy_limit:
            overspend_alerts.append({
                "category": category,
                "current": percentage,
                "healthy": healthy_limit,
                "excess": percentage - healthy_limit,
                "amount": amount
            })
    
    if overspend_alerts:
        for alert in sorted(overspend_alerts, key=lambda x: x['excess'], reverse=True):
            st.markdown(f"""
            <div class="overspend-alert">
                <h4>🚨 {alert['category']}</h4>
                <p><strong>Current:</strong> {alert['current']:.1f}% of income (₹{alert['amount']:,.0f})</p>
                <p><strong>Recommended:</strong> {alert['healthy']:.1f}% of income</p>
                <p><strong>Overspending:</strong> {alert['excess']:.1f}% (₹{alert['amount'] - (alert['healthy']/100 * st.session_state.income):,.0f})</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("🎉 Great job! You're spending within healthy limits across all categories.")
    
    # AI Saving Tips
    st.subheader("💡 Personalized Saving Tips")
    
    # Generate personalized tips based on spending patterns
    tips = []
    
    # Food delivery tip
    food_delivery = df[df['subcategory'].isin(['Swiggy', 'Zomato'])]['amount'].sum()
    if food_delivery > st.session_state.income * 0.08:  # More than 8% on delivery
        potential_saving = food_delivery * 0.3
        tips.append(f"🍕 **Food Delivery Optimization**: You spent ₹{food_delivery:,.0f} on Swiggy/Zomato. Try cooking at home 3 days a week to save ₹{potential_saving:,.0f}/month.")
    
    # Transportation tip
    ride_sharing = df[df['subcategory'].isin(['Uber', 'Ola'])]['amount'].sum()
    if ride_sharing > 1000:
        potential_saving = ride_sharing * 0.4
        tips.append(f"🚗 **Transportation Smart**: Consider using public transport or carpooling. Could save ₹{potential_saving:,.0f}/month from your ₹{ride_sharing:,.0f} ride-sharing expenses.")
    
    # Shopping tip
    shopping_total = category_spending.get("🛒 Shopping", 0)
    if shopping_total > st.session_state.income * 0.15:
        potential_saving = shopping_total * 0.2
        tips.append(f"🛒 **Shopping Strategy**: Implement a 24-hour rule before purchases above ₹500. This could save ₹{potential_saving:,.0f}/month.")
    
    # Entertainment tip
    entertainment = category_spending.get("🎬 Entertainment", 0)
    if entertainment > st.session_state.income * 0.1:
        potential_saving = entertainment * 0.25
        tips.append(f"🎬 **Entertainment Budget**: Look for free activities and group discounts. Potential saving: ₹{potential_saving:,.0f}/month.")
    
    # General saving tip
    if savings_rate < 20:
        tips.append("💰 **Savings Boost**: Aim to save at least 20% of your income. Set up automatic transfers to a savings account on salary day.")
    
    # Emergency fund tip
    emergency_fund = df[df['subcategory'] == 'Emergency Fund']['amount'].sum()
    if emergency_fund < st.session_state.income * 3:
        tips.append("🚨 **Emergency Fund**: Build an emergency fund worth 6-12 months of expenses for financial security.")
    
    if tips:
        for i, tip in enumerate(tips, 1):
            st.markdown(f"""
            <div class="saving-tip">
                <h5>Tip {i}:</h5>
                <p>{tip}</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Financial Health Score
    st.header("🏥 Financial Health Score")
    
    # Calculate score based on various factors
    score = 100
    
    # Savings rate (40 points)
    if savings_rate >= 30:
        savings_score = 40
    elif savings_rate >= 20:
        savings_score = 30
    elif savings_rate >= 10:
        savings_score = 20
    elif savings_rate >= 0:
        savings_score = 10
    else:
        savings_score = 0
    
    # Spending distribution (30 points)
    distribution_score = 30
    for alert in overspend_alerts:
        distribution_score -= min(alert['excess'] * 2, 10)
    distribution_score = max(0, distribution_score)
    
    # Emergency fund (30 points)
    emergency_score = min(emergency_fund / (st.session_state.income * 6) * 30, 30)
    
    total_score = savings_score + distribution_score + emergency_score
    
    # Display score with color coding
    if total_score >= 80:
        color = "#4ECDC4"
        status = "Excellent 🌟"
    elif total_score >= 60:
        color = "#FFD93D"
        status = "Good 👍"
    elif total_score >= 40:
        color = "#FF9F43"
        status = "Fair ⚠️"
    else:
        color = "#FF6B6B"
        status = "Needs Improvement 🚨"
    
    # Create gauge chart
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = total_score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': f"Financial Health: {status}"},
        delta = {'reference': 80},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': color},
            'steps': [
                {'range': [0, 40], 'color': "#ffcccc"},
                {'range': [40, 60], 'color': "#ffe6cc"},
                {'range': [60, 80], 'color': "#ffffcc"},
                {'range': [80, 100], 'color': "#ccffcc"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig_gauge.update_layout(height=300)
    st.plotly_chart(fig_gauge, use_container_width=True)
    
    # Score breakdown
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Savings Score", f"{savings_score:.0f}/40")
    with col2:
        st.metric("📊 Distribution Score", f"{distribution_score:.0f}/30")
    with col3:
        st.metric("🚨 Emergency Fund Score", f"{emergency_score:.0f}/30")
    
    # Recent transactions
    st.header("📋 Recent Transactions")
    recent_df = df.sort_values('date', ascending=False).head(10)
    
    # Format the dataframe for display
    display_df = recent_df.copy()
    display_df['amount'] = display_df['amount'].apply(lambda x: f"₹{x:,.0f}")
    display_df['date'] = display_df['date'].dt.strftime('%d %b %Y')
    display_df = display_df[['date', 'category', 'subcategory', 'amount', 'description']]
    display_df.columns = ['Date', 'Category', 'Type', 'Amount', 'Description']
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)

else:
    # Welcome screen
    st.markdown("""
    <div style="text-align: center; padding: 3rem;">
        <h2>Welcome to Your AI Finance Advisor! 🤖💰</h2>
        <p style="font-size: 1.2rem; margin: 2rem 0;">
            Start by adding your monthly expenses in the sidebar to get personalized insights and saving tips.
        </p>
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 2rem; border-radius: 15px; color: white; margin: 2rem 0;">
            <h3>🎯 What You'll Get:</h3>
            <ul style="text-align: left; margin: 1rem 2rem;">
                <li>🔍 Smart spending analysis</li>
                <li>⚠️ Overspending alerts</li>
                <li>💡 Personalized saving tips</li>
                <li>📊 Visual expense tracking</li>
                <li>🏥 Financial health score</li>
            </ul>
        </div>
        <p style="font-size: 1rem; color: #666;">
            💡 <strong>Quick Start:</strong> Click "📊 Load Sample Data" in the sidebar to see the app in action!
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; margin-top: 2rem;">
    <p>💰 AI-Powered Personal Finance Advisor | Made with ❤️ using Streamlit</p>
    <p>💡 <strong>Tip:</strong> Regular tracking leads to better financial decisions!</p>
</div>
""", unsafe_allow_html=True)