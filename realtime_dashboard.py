import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Live Fraud Dashboard",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Premium Dark CSS injection
st.markdown("""
<style>
    .reportview-container {
        background: #0b0f19;
    }
    h1, h2, h3 {
        color: #ffffff !important;
        font-family: 'Inter', sans-serif;
    }
    .metric-container {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .metric-label {
        color: #94a3b8;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🚨 Live Risk & Fraud Analytics Engine")
st.markdown("<p style='color: #94a3b8;'>Real-time AI pattern detection and live monitoring dashboard.</p>", unsafe_allow_html=True)

# Define the live refresh fragment
@st.fragment(run_every="3s")
def live_dashboard():
    try:
        df = pd.read_csv('scored_transactions.csv')
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Ensure we sort by time to get latest
        df = df.sort_values('timestamp')
        
        total_txns = len(df)
        high_risk_txns = len(df[df['risk_score'] >= 70])
        total_volume = df['amount'].sum()
        latest_txn_time = df['timestamp'].max().strftime("%H:%M:%S")
        
        # KPIs
        cols = st.columns(4)
        with cols[0]:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">Total Transactions</div>
                <div class="metric-value" style="color: #38bdf8;">{total_txns:,}</div>
            </div>
            """, unsafe_allow_html=True)
        with cols[1]:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">High Risk Alerts</div>
                <div class="metric-value" style="color: #ef4444;">{high_risk_txns:,}</div>
            </div>
            """, unsafe_allow_html=True)
        with cols[2]:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">Total Volume</div>
                <div class="metric-value" style="color: #4ade80;">${total_volume:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        with cols[3]:
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-label">Last Update</div>
                <div class="metric-value" style="color: #ffffff;">{latest_txn_time}</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("---")
        
        # Charts Row 1
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Live Transaction Volume (Last 50)")
            tail_df = df.tail(50).copy()
            # Convert IDs to strings just in case
            tail_df['transaction_id'] = tail_df['transaction_id'].astype(str)
            fig = px.bar(tail_df, x='transaction_id', y='amount', color='risk_score',
                         color_continuous_scale=[(0, '#38bdf8'), (0.7, '#facc15'), (1, '#ef4444')],
                         title="Latest Transactions by Risk")
            fig.update_layout(template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="Transaction ID", yaxis_title="Amount ($)")
            st.plotly_chart(fig, use_container_width=True)
            
        with c2:
            st.subheader("Risk Score Distribution")
            fig2 = px.histogram(df, x='risk_score', nbins=20, color_discrete_sequence=['#ef4444'],
                                title="Overall Risk Assessment")
            fig2.add_vline(x=70, line_dash="dash", line_color="white", annotation_text="Threshold")
            fig2.update_layout(template="plotly_dark", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis_title="Risk Score (0-100)", yaxis_title="Frequency")
            st.plotly_chart(fig2, use_container_width=True)
            
        # Recent Anomalies
        st.subheader("Recent High-Risk Transactions (Score >= 70)")
        anomalies = df[df['risk_score'] >= 70].tail(10).sort_values('timestamp', ascending=False)
        st.dataframe(anomalies[['transaction_id', 'timestamp', 'amount', 'risk_score', 'risk_reasons']], use_container_width=True)
        
    except Exception as e:
        st.error(f"Waiting for data... ({e})")

# Run the live fragment
live_dashboard()
