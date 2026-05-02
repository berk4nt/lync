"""
Streamlit Dashboard for AI DevOps Co-Pilot
Real-time monitoring and visualization of PR risk analysis
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import httpx
import asyncio
from typing import List, Dict, Any

# Page configuration
st.set_page_config(
    page_title="AI DevOps Co-Pilot Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://localhost:8000"

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .risk-critical { color: #dc3545; font-weight: bold; }
    .risk-high { color: #fd7e14; font-weight: bold; }
    .risk-medium { color: #ffc107; font-weight: bold; }
    .risk-low { color: #28a745; font-weight: bold; }
</style>
""", unsafe_allow_html=True)


def get_risk_color(risk_level: str) -> str:
    """Get color for risk level"""
    colors = {
        "CRITICAL": "#dc3545",
        "HIGH": "#fd7e14",
        "MEDIUM": "#ffc107",
        "LOW": "#28a745"
    }
    return colors.get(risk_level, "#6c757d")


def create_risk_gauge(risk_score: int, risk_level: str) -> go.Figure:
    """Create a gauge chart for risk score"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=risk_score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': f"Risk Score<br><span style='font-size:0.8em'>{risk_level}</span>"},
        delta={'reference': 50},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': get_risk_color(risk_level)},
            'steps': [
                {'range': [0, 25], 'color': "lightgreen"},
                {'range': [25, 50], 'color': "lightyellow"},
                {'range': [50, 75], 'color': "orange"},
                {'range': [75, 100], 'color': "lightcoral"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 75
            }
        }
    ))
    fig.update_layout(height=300)
    return fig


def create_risk_distribution_chart(data: List[Dict]) -> go.Figure:
    """Create risk level distribution pie chart"""
    if not data:
        return go.Figure()
    
    risk_counts = {"LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
    for item in data:
        risk_level = item.get("risk_level", "MEDIUM")
        risk_counts[risk_level] = risk_counts.get(risk_level, 0) + 1
    
    fig = go.Figure(data=[go.Pie(
        labels=list(risk_counts.keys()),
        values=list(risk_counts.values()),
        marker=dict(colors=[get_risk_color(level) for level in risk_counts.keys()]),
        hole=0.4
    )])
    fig.update_layout(
        title="Risk Level Distribution",
        height=300
    )
    return fig


def create_timeline_chart(data: List[Dict]) -> go.Figure:
    """Create timeline chart of risk scores"""
    if not data:
        return go.Figure()
    
    df = pd.DataFrame(data)
    df['created_at'] = pd.to_datetime(df['created_at'])
    df = df.sort_values('created_at')
    
    fig = px.line(
        df,
        x='created_at',
        y='risk_score',
        color='risk_level',
        markers=True,
        title="Risk Score Timeline",
        color_discrete_map={
            "LOW": "#28a745",
            "MEDIUM": "#ffc107",
            "HIGH": "#fd7e14",
            "CRITICAL": "#dc3545"
        }
    )
    fig.update_layout(height=400)
    return fig


# Sidebar
st.sidebar.title("🤖 AI DevOps Co-Pilot")
st.sidebar.markdown("---")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["📊 Dashboard", "📋 PR Analysis", "⚙️ Settings", "📖 Documentation"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Quick Stats")

# Mock data for demonstration
mock_stats = {
    "total_prs": 127,
    "analyzed_today": 8,
    "critical_alerts": 2,
    "avg_risk_score": 42
}

st.sidebar.metric("Total PRs Analyzed", mock_stats["total_prs"])
st.sidebar.metric("Analyzed Today", mock_stats["analyzed_today"])
st.sidebar.metric("Critical Alerts", mock_stats["critical_alerts"], delta="-1")
st.sidebar.metric("Avg Risk Score", mock_stats["avg_risk_score"], delta="-5")

# Main content
if page == "📊 Dashboard":
    st.title("📊 Real-Time Dashboard")
    st.markdown("Monitor PR risk analysis in real-time")
    
    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total PRs",
            value="127",
            delta="12 this week"
        )
    
    with col2:
        st.metric(
            label="High Risk PRs",
            value="15",
            delta="-3 from last week",
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="Avg Response Time",
            value="2.3s",
            delta="-0.5s"
        )
    
    with col4:
        st.metric(
            label="Success Rate",
            value="98.5%",
            delta="1.2%"
        )
    
    st.markdown("---")
    
    # Charts row
    col1, col2 = st.columns(2)
    
    with col1:
        # Mock data for gauge
        st.plotly_chart(
            create_risk_gauge(68, "HIGH"),
            use_container_width=True
        )
    
    with col2:
        # Mock data for distribution
        mock_data = [
            {"risk_level": "LOW", "count": 45},
            {"risk_level": "MEDIUM", "count": 52},
            {"risk_level": "HIGH", "count": 25},
            {"risk_level": "CRITICAL", "count": 5}
        ]
        st.plotly_chart(
            create_risk_distribution_chart(mock_data),
            use_container_width=True
        )
    
    # Timeline chart
    st.markdown("### Recent Analysis Timeline")
    mock_timeline = [
        {"created_at": datetime.now() - timedelta(hours=i), "risk_score": 30 + i*5, "risk_level": "MEDIUM"}
        for i in range(24)
    ]
    st.plotly_chart(
        create_timeline_chart(mock_timeline),
        use_container_width=True
    )
    
    # Recent PRs table
    st.markdown("### Recent PR Analysis")
    recent_prs = pd.DataFrame([
        {
            "PR #": "1247",
            "Repository": "org/payment-service",
            "Risk Level": "HIGH",
            "Risk Score": 78,
            "Status": "Analyzed",
            "Time": "5 min ago"
        },
        {
            "PR #": "1246",
            "Repository": "org/auth-service",
            "Risk Level": "MEDIUM",
            "Risk Score": 45,
            "Status": "Analyzed",
            "Time": "15 min ago"
        },
        {
            "PR #": "1245",
            "Repository": "org/api-gateway",
            "Risk Level": "LOW",
            "Risk Score": 22,
            "Status": "Analyzed",
            "Time": "1 hour ago"
        }
    ])
    
    st.dataframe(
        recent_prs,
        use_container_width=True,
        hide_index=True
    )

elif page == "📋 PR Analysis":
    st.title("📋 PR Analysis Details")
    
    # PR selector
    pr_number = st.text_input("Enter PR Number", "1247")
    repository = st.text_input("Repository", "org/payment-service")
    
    if st.button("Analyze PR", type="primary"):
        with st.spinner("Analyzing PR..."):
            # Mock analysis result
            st.success("Analysis complete!")
            
            # Display results
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("### Risk Assessment")
                st.plotly_chart(
                    create_risk_gauge(78, "HIGH"),
                    use_container_width=True
                )
                
                st.markdown("### Primary Concerns")
                concerns = [
                    "❌ Critical business logic modified without tests",
                    "⚠️ Environment variable changed: PAYMENT_GATEWAY_URL",
                    "⚠️ High dependency impact (11 transitive dependencies)",
                    "⚠️ Configuration file modified in production environment"
                ]
                for concern in concerns:
                    st.markdown(f"- {concern}")
            
            with col2:
                st.markdown("### PR Details")
                st.info(f"""
                **PR Number:** #{pr_number}  
                **Repository:** {repository}  
                **Author:** john.doe  
                **Files Changed:** 3  
                **Lines Added:** 47  
                **Lines Removed:** 12  
                """)
                
                st.markdown("### Actions Taken")
                st.success("✅ Slack notification sent")
                st.success("✅ Jira ticket created")
                st.warning("⏸️ Deployment frozen")
                st.success("✅ Senior review requested")
            
            # Persona explanations
            st.markdown("---")
            st.markdown("### Persona-Aware Explanations")
            
            tab1, tab2, tab3, tab4 = st.tabs([
                "👨‍💻 Junior Developer",
                "👨‍🔬 Senior Developer",
                "👔 Engineering Manager",
                "🔧 SRE"
            ])
            
            with tab1:
                st.markdown("""
                **What's happening:**  
                This PR changes the payment service, which is a critical part of our system. 
                Think of it like modifying the cash register in a store - we need to be extra careful!
                
                **What you should do:**
                1. Review the changed files in `src/services/paymentService.js`
                2. Add unit tests for the new retry logic
                3. Ask a senior developer to review the changes
                4. Test the changes in the staging environment
                """)
            
            with tab2:
                st.markdown("""
                **Technical Analysis:**  
                Payment service modification with retry logic implementation. Missing test coverage 
                for edge cases. Environment variable change requires configuration review.
                
                **Recommended Actions:**
                1. Add comprehensive test coverage (unit + integration)
                2. Review retry logic for idempotency
                3. Validate environment variable changes across all environments
                4. Consider circuit breaker pattern for payment gateway failures
                """)
            
            with tab3:
                st.markdown("""
                **Business Impact:**  
                High-risk changes to payment processing system. Potential revenue impact if issues occur.
                
                **Management Actions:**
                1. Schedule deployment during low-traffic window
                2. Ensure rollback plan is ready
                3. Monitor payment success rates post-deployment
                4. Consider phased rollout (canary deployment)
                """)
            
            with tab4:
                st.markdown("""
                **Operational Concerns:**  
                Payment gateway integration changes. Monitoring and alerting requirements.
                
                **SRE Actions:**
                1. Update monitoring dashboards for new retry metrics
                2. Set up alerts for payment failure rate spikes
                3. Prepare runbook for payment gateway issues
                4. Verify logging includes transaction IDs for debugging
                """)

elif page == "⚙️ Settings":
    st.title("⚙️ Settings")
    
    st.markdown("### API Configuration")
    api_url = st.text_input("API Base URL", API_BASE_URL)
    
    st.markdown("### Risk Thresholds")
    col1, col2 = st.columns(2)
    with col1:
        low_threshold = st.slider("Low Risk Threshold", 0, 100, 25)
        medium_threshold = st.slider("Medium Risk Threshold", 0, 100, 50)
    with col2:
        high_threshold = st.slider("High Risk Threshold", 0, 100, 75)
        critical_threshold = st.slider("Critical Risk Threshold", 0, 100, 90)
    
    st.markdown("### Notification Settings")
    slack_enabled = st.checkbox("Enable Slack Notifications", value=True)
    jira_enabled = st.checkbox("Enable Jira Integration", value=True)
    email_enabled = st.checkbox("Enable Email Alerts", value=False)
    
    if st.button("Save Settings", type="primary"):
        st.success("Settings saved successfully!")

elif page == "📖 Documentation":
    st.title("📖 Documentation")
    
    st.markdown("""
    ## AI DevOps Co-Pilot
    
    ### Overview
    Pre-Deployment Risk Analyzer for Regulated Enterprises using IBM Bob, watsonx.ai, and watsonx Orchestrate.
    
    ### Features
    - 🔍 **Automated Code Analysis**: IBM Bob analyzes code changes and detects risk indicators
    - 🤖 **AI Risk Scoring**: watsonx.ai calculates risk scores using hybrid algorithm
    - 👥 **Persona-Aware Explanations**: Customized explanations for different roles
    - 🔄 **Automated Workflows**: watsonx Orchestrate triggers actions based on risk levels
    
    ### Risk Levels
    - **LOW (0-25)**: Minor changes, documentation updates
    - **MEDIUM (26-50)**: Regular code changes with tests
    - **HIGH (51-75)**: Critical path changes, missing tests
    - **CRITICAL (76-100)**: High-risk changes requiring immediate attention
    
    ### Workflow Actions
    - **LOW**: Slack notification to team channel
    - **MEDIUM**: Slack notification + Jira ticket
    - **HIGH**: Slack alert + Jira ticket + Senior review request
    - **CRITICAL**: All above + Deployment freeze + Manager notification
    
    ### API Endpoints
    - `POST /webhook/github` - GitHub webhook handler
    - `GET /health` - Health check
    - `GET /` - API information
    
    ### Getting Started
    1. Configure GitHub webhook to point to `/webhook/github`
    2. Set up environment variables (see `.env.example`)
    3. Start the backend: `uvicorn app.main:app --reload`
    4. Access dashboard: `streamlit run dashboard/app.py`
    
    ### Support
    For issues or questions, please contact the DevOps team.
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "AI DevOps Co-Pilot v1.0.0 | Made with ❤️ using IBM Watson"
    "</div>",
    unsafe_allow_html=True
)

# Made with Bob