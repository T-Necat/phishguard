"""
Custom CSS styles for PhishGuard UI - Professional Theme
"""

def get_custom_css() -> str:
    """
    Get custom CSS styling for the application - Professional minimal design
    
    Returns:
        CSS string to be injected into Streamlit
    """
    return """
    <style>
    /* Import professional font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Root variables */
    :root {
        --primary-color: #1a56db;
        --primary-hover: #1e40af;
        --success-color: #059669;
        --warning-color: #d97706;
        --danger-color: #dc2626;
        --critical-color: #991b1b;
        --text-primary: #111827;
        --text-secondary: #4b5563;
        --text-muted: #6b7280;
        --bg-primary: #ffffff;
        --bg-secondary: #f9fafb;
        --bg-tertiary: #f3f4f6;
        --border-color: #e5e7eb;
        --border-radius: 8px;
    }
    
    /* Main container */
    .main {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Header styling */
    h1 {
        font-weight: 700;
        color: var(--text-primary);
        font-size: 1.75rem;
        margin-bottom: 0.5rem;
    }
    
    h2 {
        font-weight: 600;
        color: var(--text-primary);
        font-size: 1.25rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    
    h3 {
        font-weight: 600;
        color: var(--text-secondary);
        font-size: 1rem;
        margin-top: 1rem;
    }
    
    /* Risk badge styling - Professional */
    .risk-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.625rem 1.25rem;
        border-radius: var(--border-radius);
        font-weight: 600;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.025em;
    }
    
    .risk-critical {
        background-color: #fef2f2;
        color: var(--critical-color);
        border: 1px solid #fecaca;
    }
    
    .risk-high {
        background-color: #fff7ed;
        color: #c2410c;
        border: 1px solid #fed7aa;
    }
    
    .risk-medium {
        background-color: #fffbeb;
        color: #b45309;
        border: 1px solid #fde68a;
    }
    
    .risk-low {
        background-color: #f0fdf4;
        color: var(--success-color);
        border: 1px solid #bbf7d0;
    }
    
    /* Confidence display */
    .confidence-value {
        font-size: 2rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    
    .confidence-label {
        font-size: 0.875rem;
        color: var(--text-muted);
        font-weight: 500;
    }
    
    /* Indicator card - Clean design */
    .indicator-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-left: 3px solid;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 var(--border-radius) var(--border-radius) 0;
    }
    
    .indicator-critical { border-left-color: var(--critical-color); }
    .indicator-high { border-left-color: #ea580c; }
    .indicator-medium { border-left-color: var(--warning-color); }
    .indicator-low { border-left-color: var(--success-color); }
    
    .indicator-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    
    .indicator-type {
        font-weight: 600;
        color: var(--text-primary);
        font-size: 0.875rem;
    }
    
    .indicator-severity {
        font-size: 0.75rem;
        font-weight: 500;
        padding: 0.25rem 0.5rem;
        border-radius: 4px;
        text-transform: uppercase;
    }
    
    .severity-critical { background: #fef2f2; color: var(--critical-color); }
    .severity-high { background: #fff7ed; color: #c2410c; }
    .severity-medium { background: #fffbeb; color: #b45309; }
    .severity-low { background: #f0fdf4; color: var(--success-color); }
    
    .indicator-description {
        color: var(--text-secondary);
        font-size: 0.875rem;
        margin-bottom: 0.5rem;
    }
    
    .indicator-evidence {
        font-family: 'Monaco', 'Menlo', monospace;
        background: var(--bg-tertiary);
        padding: 0.5rem;
        border-radius: 4px;
        font-size: 0.8125rem;
        color: var(--text-secondary);
        word-break: break-all;
    }
    
    /* Recommendation list - Clean */
    .recommendation-item {
        display: flex;
        align-items: flex-start;
        padding: 0.75rem;
        margin: 0.5rem 0;
        background: #eff6ff;
        border: 1px solid #dbeafe;
        border-radius: var(--border-radius);
    }
    
    .recommendation-number {
        flex-shrink: 0;
        width: 1.5rem;
        height: 1.5rem;
        background: var(--primary-color);
        color: white;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.75rem;
    }
    
    .recommendation-text {
        color: var(--text-secondary);
        font-size: 0.875rem;
    }
    
    /* Section divider */
    .section-divider {
        height: 1px;
        background: var(--border-color);
        margin: 1.5rem 0;
    }
    
    /* Card container */
    .card {
        background: var(--bg-primary);
        border: 1px solid var(--border-color);
        border-radius: var(--border-radius);
        padding: 1.5rem;
    }
    
    /* Status indicator */
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
        margin-right: 0.5rem;
    }
    
    .status-connected { background-color: var(--success-color); }
    .status-disconnected { background-color: var(--danger-color); }
    
    /* Form styling */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border-radius: var(--border-radius);
        border: 1px solid var(--border-color);
        font-family: 'Inter', sans-serif;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 2px rgba(26, 86, 219, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        background-color: var(--primary-color);
        color: white;
        font-weight: 500;
        border-radius: var(--border-radius);
        padding: 0.625rem 1.25rem;
        border: none;
        font-family: 'Inter', sans-serif;
        transition: background-color 0.2s;
    }
    
    .stButton > button:hover {
        background-color: var(--primary-hover);
    }
    
    /* Radio/checkbox styling */
    .stRadio > div {
        gap: 0.5rem;
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        border-radius: var(--border-radius);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        border-bottom: 1px solid var(--border-color);
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1rem;
        font-weight: 500;
        color: var(--text-secondary);
    }
    
    .stTabs [aria-selected="true"] {
        color: var(--primary-color);
        border-bottom: 2px solid var(--primary-color);
    }
    
    /* Info box */
    .info-box {
        background: #f8fafc;
        border: 1px solid var(--border-color);
        border-radius: var(--border-radius);
        padding: 1rem;
        color: var(--text-secondary);
        font-size: 0.875rem;
    }
    
    /* JSON viewer */
    .json-container {
        background: #1e293b;
        border-radius: var(--border-radius);
        padding: 1rem;
        overflow-x: auto;
    }
    
    /* Metric display */
    .metric-container {
        text-align: center;
        padding: 1rem;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--text-primary);
    }
    
    .metric-label {
        font-size: 0.875rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    </style>
    """


# Color mappings for risk levels
RISK_COLORS = {
    "critical": "#991b1b",
    "high": "#ea580c",
    "medium": "#d97706",
    "low": "#059669"
}

RISK_LABELS = {
    "critical": "Critical Risk",
    "high": "High Risk",
    "medium": "Medium Risk",
    "low": "Low Risk"
}
