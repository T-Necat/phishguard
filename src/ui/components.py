"""
Professional UI components for PhishGuard
"""
import json
from typing import List
import streamlit as st

from src.models.schemas import AnalysisResult, Indicator, RiskLevel, Severity
from src.ui.styles import RISK_COLORS, RISK_LABELS


def render_ground_truth_comparison(result: AnalysisResult, ground_truth: dict) -> None:
    """
    Render ground truth comparison with model prediction
    
    Args:
        result: Model's AnalysisResult
        ground_truth: Ground truth data from dataset
    """
    st.markdown("### Ground Truth vs. Prediction")
    
    # Create comparison columns
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### Ground Truth")
        gt_label = ground_truth.get('label_text', 'Unknown')
        gt_is_phishing = ground_truth.get('is_phishing', False)
        
        if gt_is_phishing:
            st.markdown(f'<div class="risk-badge risk-high">✓ {gt_label}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="risk-badge risk-low">✓ {gt_label}</div>', unsafe_allow_html=True)
        
        if ground_truth.get('attack_type'):
            st.caption(f"**Attack Type:** {ground_truth['attack_type']}")
        if ground_truth.get('confidence_expected'):
            st.caption(f"**Expected Confidence:** {ground_truth['confidence_expected']:.0f}%")
    
    with col2:
        st.markdown("#### Model Prediction")
        pred_label = "Phishing" if result.is_phishing else "Legitimate"
        
        if result.is_phishing:
            st.markdown(f'<div class="risk-badge risk-high">🤖 {pred_label}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="risk-badge risk-low">🤖 {pred_label}</div>', unsafe_allow_html=True)
        
        if result.attack_type:
            st.caption(f"**Detected Attack:** {result.attack_type}")
        st.caption(f"**Model Confidence:** {result.confidence}%")
    
    with col3:
        st.markdown("#### Accuracy")
        
        # Check if prediction matches ground truth
        is_correct = result.is_phishing == gt_is_phishing
        
        if is_correct:
            st.markdown('<div class="risk-badge risk-low" style="background: #10b981;">✓ CORRECT</div>', unsafe_allow_html=True)
            st.success("Model prediction matches ground truth!")
        else:
            st.markdown('<div class="risk-badge risk-critical" style="background: #ef4444;">✗ INCORRECT</div>', unsafe_allow_html=True)
            if result.is_phishing and not gt_is_phishing:
                st.error("**False Positive:** Legitimate email classified as phishing")
            else:
                st.error("**False Negative:** Phishing email classified as legitimate")
        
        # Confidence comparison
        if ground_truth.get('confidence_expected'):
            confidence_diff = abs(result.confidence - ground_truth['confidence_expected'])
            st.caption(f"**Confidence Diff:** ±{confidence_diff:.1f}%")
    
    # Additional metadata
    if ground_truth.get('source_dataset') or ground_truth.get('notes'):
        with st.expander("Dataset Information"):
            if ground_truth.get('sample_id'):
                st.text(f"Sample ID: {ground_truth['sample_id']}")
            if ground_truth.get('source_dataset'):
                st.text(f"Source: {ground_truth['source_dataset']}")
            if ground_truth.get('notes'):
                st.text(f"Notes: {ground_truth['notes']}")


def render_risk_badge(risk_level, is_phishing: bool) -> None:
    """
    Render risk level badge with professional styling
    """
    # Handle both enum and string values
    risk_value = risk_level.value if isinstance(risk_level, RiskLevel) else str(risk_level)
    
    risk_class = f"risk-{risk_value}"
    status = "PHISHING DETECTED" if is_phishing else "LEGITIMATE"
    risk_label = RISK_LABELS.get(risk_value, "Unknown Risk")
    
    st.markdown(
        f"""
        <div class="risk-badge {risk_class}">
            {risk_label} &mdash; {status}
        </div>
        """,
        unsafe_allow_html=True
    )


def render_confidence_score(confidence: int) -> None:
    """
    Render confidence score with clean design
    """
    col1, col2 = st.columns([1, 3])
    
    with col1:
        st.markdown(
            f"""
            <div class="metric-container">
                <div class="metric-value">{confidence}%</div>
                <div class="metric-label">Confidence</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col2:
        st.progress(confidence / 100)
        
        if confidence >= 80:
            level = "High confidence in assessment"
        elif confidence >= 60:
            level = "Moderate confidence"
        else:
            level = "Low confidence - review manually"
        
        st.caption(level)


def render_indicators(indicators: List[Indicator]) -> None:
    """
    Render detected indicators with clean grouping
    """
    if not indicators:
        st.info("No specific indicators detected.")
        return
    
    st.markdown("### Detected Indicators")
    
    # Group by severity
    grouped = {"critical": [], "high": [], "medium": [], "low": []}
    
    for indicator in indicators:
        # Handle both enum and string values
        if isinstance(indicator.severity, Severity):
            severity = indicator.severity.value
        elif isinstance(indicator.severity, str):
            severity = indicator.severity.lower()
        else:
            severity = str(indicator.severity).lower()
        
        # Ensure severity is valid
        if severity in grouped:
            grouped[severity].append(indicator)
        else:
            # Default to medium if unknown
            grouped["medium"].append(indicator)
    
    # Render each group
    for severity_level in ["critical", "high", "medium", "low"]:
        items = grouped[severity_level]
        if items:
            with st.expander(
                f"{severity_level.title()} ({len(items)})", 
                expanded=(severity_level in ["critical", "high"])
            ):
                for indicator in items:
                    render_indicator_card(indicator, severity_level)


def render_indicator_card(indicator: Indicator, severity: str) -> None:
    """
    Render a single indicator with professional card design
    """
    # Handle both enum and string values for severity
    severity_value = severity.value if hasattr(severity, 'value') else str(severity)
    indicator_type = indicator.type.replace('_', ' ').title()
    
    st.markdown(
        f"""
        <div class="indicator-card indicator-{severity_value}">
            <div class="indicator-header">
                <span class="indicator-type">{indicator_type}</span>
                <span class="indicator-severity severity-{severity_value}">{severity_value}</span>
            </div>
            <div class="indicator-description">{indicator.description}</div>
            <div class="indicator-evidence">{indicator.evidence}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_recommendations(recommendations: List[str]) -> None:
    """
    Render actionable recommendations
    """
    if not recommendations:
        return
    
    st.markdown("### Recommendations")
    
    for i, rec in enumerate(recommendations, 1):
        st.markdown(
            f"""
            <div class="recommendation-item">
                <div class="recommendation-number">{i}</div>
                <div class="recommendation-text">{rec}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


def render_json_output(result: AnalysisResult) -> None:
    """
    Render raw JSON output
    """
    with st.expander("Raw JSON Response"):
        st.code(result.model_dump_json(indent=2), language="json")


def render_analysis_summary(result: AnalysisResult, ground_truth: dict = None) -> None:
    """
    Render analysis summary with ground truth comparison
    """
    st.markdown("### Summary")
    st.write(result.explanation)
    
    # Show attack type with ground truth comparison
    if result.attack_type or result.targeted_brand or ground_truth:
        st.markdown("---")
        
        # Attack Type comparison
        if result.attack_type:
            gt_attack = ground_truth.get('attack_type') if ground_truth else None
            if gt_attack:
                match_icon = "✓" if result.attack_type.lower() in gt_attack.lower() or gt_attack.lower() in result.attack_type.lower() else "≠"
                st.markdown(f"**Detected Attack:** {result.attack_type} &nbsp;&nbsp; {match_icon} &nbsp;&nbsp; **Ground Truth:** {gt_attack}")
            else:
                st.markdown(f"**Detected Attack:** {result.attack_type}")
        
        # Targeted Brand
        if result.targeted_brand:
            st.markdown(f"**Targeted Brand:** {result.targeted_brand}")
        
        # Ground Truth info (if no attack detected but ground truth exists)
        if ground_truth and not result.attack_type:
            gt_label = ground_truth.get('label_text', '')
            gt_attack = ground_truth.get('attack_type')
            
            if gt_label:
                is_correct = (result.is_phishing == ground_truth.get('is_phishing', False))
                status_icon = "✓" if is_correct else "✗"
                status_color = "#10b981" if is_correct else "#ef4444"
                st.markdown(f"**Ground Truth:** <span style='color:{status_color}'>{status_icon} {gt_label}</span>", unsafe_allow_html=True)
            
            if gt_attack:
                st.markdown(f"**Expected Attack Type:** {gt_attack}")


def render_connection_status(is_connected: bool) -> None:
    """
    Render LM Studio connection status
    """
    if is_connected:
        st.sidebar.markdown(
            '<span class="status-dot status-connected"></span> Connected',
            unsafe_allow_html=True
        )
    else:
        st.sidebar.markdown(
            '<span class="status-dot status-disconnected"></span> Disconnected',
            unsafe_allow_html=True
        )
        st.sidebar.caption("Ensure LM Studio is running on localhost:12345")


def render_empty_state() -> None:
    """
    Render empty state with clean design
    """
    st.markdown(
        """
        <div class="info-box">
            <strong>Welcome to PhishGuard</strong><br><br>
            Select an input method on the left panel to analyze an email for phishing indicators.
            <br><br>
            <strong>Available options:</strong><br>
            • Select from test dataset samples<br>
            • Enter email details manually
        </div>
        """,
        unsafe_allow_html=True
    )


def render_error_message(error: str) -> None:
    """Render error message"""
    st.error(f"Error: {error}")


def render_success_message(message: str) -> None:
    """Render success message"""
    st.success(message)


def render_full_results(result: AnalysisResult, ground_truth: dict = None) -> None:
    """
    Render complete analysis results with professional layout
    
    Args:
        result: AnalysisResult object with detection results
        ground_truth: Optional ground truth data from dataset
    """
    # Risk badge at top
    render_risk_badge(result.risk_level, result.is_phishing)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # Confidence score
    render_confidence_score(result.confidence)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # Summary
    render_analysis_summary(result, ground_truth)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # Indicators
    render_indicators(result.indicators)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # Recommendations
    render_recommendations(result.recommendations)
    
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # Raw JSON
    render_json_output(result)
