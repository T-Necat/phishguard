"""
PhishGuard - Streamlit Main Application
Professional UI Design
"""
import sys
import logging
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st

from config.settings import settings
from src.core.analyzer import PhishingAnalyzer
from src.core.vlm_client import VLMClient
from src.ui.components import (
    render_full_results,
    render_empty_state,
    render_connection_status,
    render_error_message,
    render_success_message
)
from src.ui.styles import get_custom_css
from src.utils.image_utils import save_uploaded_image, validate_image_format, validate_image_size
from src.utils.validators import validate_image_file
from src.utils.dataset_loader import get_sample_list, load_text_sample, get_image_sample_path, get_ground_truth


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Page configuration
st.set_page_config(
    page_title="PhishGuard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
st.markdown(get_custom_css(), unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state variables"""
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = PhishingAnalyzer()
    
    if 'analysis_result' not in st.session_state:
        st.session_state.analysis_result = None
    
    if 'connection_checked' not in st.session_state:
        st.session_state.connection_checked = False
        st.session_state.is_connected = False
    
    if 'input_mode' not in st.session_state:
        st.session_state.input_mode = "dataset"  # "dataset" or "manual"
    
    if 'selected_sample' not in st.session_state:
        st.session_state.selected_sample = None
    
    if 'ground_truth' not in st.session_state:
        st.session_state.ground_truth = None


def check_lm_studio_connection():
    """Check LM Studio connection status"""
    if not st.session_state.connection_checked:
        with st.spinner("Checking connection..."):
            st.session_state.is_connected = st.session_state.analyzer.check_connection()
            st.session_state.connection_checked = True


def render_sidebar():
    """Render sidebar with settings"""
    st.sidebar.title("Settings")
    
    # Connection status
    st.sidebar.markdown("#### Connection")
    render_connection_status(st.session_state.is_connected)
    
    st.sidebar.markdown("---")
    
    # Model settings
    st.sidebar.markdown("#### Model Configuration")
    
    temperature = st.sidebar.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=settings.LM_STUDIO_TEMPERATURE,
        step=0.1,
        help="Lower values produce more deterministic outputs"
    )
    st.session_state.temperature = temperature
    
    st.sidebar.markdown("---")
    
    # System info
    st.sidebar.markdown("#### System")
    st.sidebar.caption(f"Model: {settings.LM_STUDIO_MODEL}")
    st.sidebar.caption(f"Endpoint: {settings.LM_STUDIO_URL}")
    
    # Refresh connection
    if st.sidebar.button("Refresh Connection", use_container_width=True):
        st.session_state.connection_checked = False
        st.rerun()


def render_text_input_section():
    """Render text input section - clean professional design"""
    
    # Input mode selector
    st.markdown("#### Input Method")
    input_mode = st.radio(
        "Select input method",
        options=["Test Dataset", "Manual Entry"],
        horizontal=True,
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    if input_mode == "Test Dataset":
        return render_dataset_selector()
    else:
        return render_manual_input_form()


def render_dataset_selector():
    """Render dataset sample selector"""
    samples = get_sample_list()
    text_samples = [s for s in samples if s.get('format') == 'text' or s['id'].startswith('text_')]
    
    if not text_samples:
        st.warning("Test dataset not found. Run `python datasets/download_dataset.py` to download.")
        return None, None, None, None, None
    
    # Separate phishing and legitimate
    phishing = [s for s in text_samples if s['label'] == 1]
    legitimate = [s for s in text_samples if s['label'] == 0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        sample_type = st.selectbox(
            "Sample Type",
            options=["Phishing Samples", "Legitimate Samples"],
            key="text_sample_type"
        )
    
    sample_list = phishing if sample_type == "Phishing Samples" else legitimate
    
    # Create dynamic key based on sample type to reset selection when type changes
    sample_key = f"text_sample_{'phishing' if sample_type == 'Phishing Samples' else 'legitimate'}"
    
    with col2:
        sample_options = {s['id']: s for s in sample_list}
        
        def format_sample(x):
            s = sample_options[x]
            parts = [x]
            if s.get('attack_type'):
                parts.append(s['attack_type'])
            if s.get('targeted_brand'):
                parts.append(f"({s['targeted_brand']})")
            return " - ".join(parts)
        
        selected_id = st.selectbox(
            "Select Sample",
            options=list(sample_options.keys()),
            format_func=format_sample,
            key=sample_key
        )
    
    if selected_id:
        sample_data = load_text_sample(selected_id)
        
        if sample_data:
            # Store selected sample ID and load ground truth
            st.session_state.selected_sample = selected_id
            st.session_state.ground_truth = get_ground_truth(selected_id)
            
            # Show preview
            st.markdown("#### Preview")
            
            with st.container():
                st.markdown(f"**From:** {sample_data['sender']}")
                st.markdown(f"**Subject:** {sample_data['subject']}")
                
                with st.expander("Email Body", expanded=True):
                    st.text(sample_data['body'])
            
            return (
                sample_data['sender'],
                sample_data.get('recipient', ''),
                sample_data['subject'],
                sample_data.get('date', ''),
                sample_data['body']
            )
    
    # Clear ground truth if no sample selected
    st.session_state.selected_sample = None
    st.session_state.ground_truth = None
    return None, None, None, None, None


def render_manual_input_form():
    """Render manual email input form"""
    
    # Clear ground truth for manual entry
    st.session_state.selected_sample = None
    st.session_state.ground_truth = None
    
    sender = st.text_input(
        "Sender Email Address",
        placeholder="sender@example.com"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        recipient = st.text_input(
            "Recipient (optional)",
            placeholder="recipient@example.com"
        )
    
    with col2:
        date = st.text_input(
            "Date (optional)",
            placeholder="2024-12-17"
        )
    
    subject = st.text_input(
        "Subject Line",
        placeholder="Enter email subject"
    )
    
    body = st.text_area(
        "Email Body",
        placeholder="Enter email body content...",
        height=250
    )
    
    return sender, recipient, subject, date, body


def render_image_input_section():
    """Render image input section"""
    
    # Input mode selector
    st.markdown("#### Input Method")
    input_mode = st.radio(
        "Select input method",
        options=["Test Dataset", "Upload Image"],
        horizontal=True,
        label_visibility="collapsed",
        key="image_input_mode"
    )
    
    st.markdown("---")
    
    if input_mode == "Test Dataset":
        return render_image_dataset_selector()
    else:
        return render_image_upload()


def render_image_dataset_selector():
    """Render image sample selector"""
    samples = get_sample_list()
    image_samples = [s for s in samples if s.get('format') == 'image' or s['id'].startswith('img_')]
    
    if not image_samples:
        st.warning("Test dataset not found. Run `python datasets/download_dataset.py` to download.")
        st.session_state.selected_image_path = None
        return None
    
    # Separate phishing and legitimate
    phishing = [s for s in image_samples if s['label'] == 1]
    legitimate = [s for s in image_samples if s['label'] == 0]
    
    col1, col2 = st.columns(2)
    
    with col1:
        sample_type = st.selectbox(
            "Sample Type",
            options=["Phishing Samples", "Legitimate Samples"],
            key="img_sample_type"
        )
    
    sample_list = phishing if sample_type == "Phishing Samples" else legitimate
    
    # Create dynamic key based on sample type to reset selection when type changes
    sample_key = f"img_sample_{'phishing' if sample_type == 'Phishing Samples' else 'legitimate'}"
    
    with col2:
        sample_options = {s['id']: s for s in sample_list}
        
        def format_sample(x):
            s = sample_options[x]
            parts = [x]
            if s.get('attack_type'):
                parts.append(s['attack_type'])
            if s.get('targeted_brand'):
                parts.append(f"({s['targeted_brand']})")
            return " - ".join(parts)
        
        selected_id = st.selectbox(
            "Select Sample",
            options=list(sample_options.keys()),
            format_func=format_sample,
            key=sample_key
        )
    
    if selected_id:
        image_path = get_image_sample_path(selected_id)
        
        if image_path:
            # Store selected sample ID and load ground truth
            st.session_state.selected_sample = selected_id
            st.session_state.ground_truth = get_ground_truth(selected_id)
            st.session_state.selected_image_path = image_path
            
            # Show preview
            st.markdown("#### Preview")
            st.image(image_path, use_container_width=True)
            st.caption(f"Sample: {selected_id}")
            
            return None  # Return None for uploaded_file, use session state path
        else:
            st.error(f"Image file not found for {selected_id}")
    
    # Clear ground truth if no sample selected
    st.session_state.selected_sample = None
    st.session_state.ground_truth = None
    st.session_state.selected_image_path = None
    return None


def render_image_upload():
    """Render image upload form"""
    # Clear ground truth for manual upload
    st.session_state.selected_sample = None
    st.session_state.ground_truth = None
    st.session_state.selected_image_path = None
    
    uploaded_file = st.file_uploader(
        "Upload Screenshot",
        type=settings.SUPPORTED_IMAGE_FORMATS,
        help=f"Supported: {', '.join(settings.SUPPORTED_IMAGE_FORMATS)}"
    )
    
    if uploaded_file:
        st.image(uploaded_file, use_container_width=True)
        file_size_mb = uploaded_file.size / (1024 * 1024)
        st.caption(f"{uploaded_file.name} ({file_size_mb:.2f} MB)")
    
    return uploaded_file


def handle_text_analysis(sender, recipient, subject, date, body):
    """Handle text-based email analysis"""
    if not sender or not subject or not body:
        render_error_message("Please fill in required fields (Sender, Subject, Body)")
        return
    
    try:
        with st.spinner("Analyzing email..."):
            result = st.session_state.analyzer.analyze_text(
                sender=sender,
                subject=subject,
                body=body,
                recipient=recipient if recipient else None,
                date=date if date else None,
                temperature=st.session_state.temperature
            )
            
            st.session_state.analysis_result = result
            render_success_message("Analysis complete")
            
    except ValueError as e:
        render_error_message(str(e))
    except Exception as e:
        render_error_message(f"Analysis failed: {str(e)}")
        logger.error(f"Analysis error: {e}", exc_info=True)


def handle_image_analysis(uploaded_file):
    """Handle image-based email analysis"""
    # Check if using test sample
    if hasattr(st.session_state, 'selected_image_path') and st.session_state.selected_image_path:
        image_path = st.session_state.selected_image_path
        
        try:
            with st.spinner("Analyzing screenshot..."):
                result = st.session_state.analyzer.analyze_image(
                    image_path=image_path,
                    temperature=st.session_state.temperature
                )
                
                st.session_state.analysis_result = result
                render_success_message("Analysis complete")
                
        except Exception as e:
            render_error_message(f"Analysis failed: {str(e)}")
            logger.error(f"Analysis error: {e}", exc_info=True)
        
        return
    
    if not uploaded_file:
        render_error_message("Please upload an image or select a test sample")
        return
    
    # Validate file
    is_valid, error_msg = validate_image_file(
        uploaded_file.name,
        uploaded_file.size,
        settings.MAX_IMAGE_SIZE_MB
    )
    
    if not is_valid:
        render_error_message(error_msg)
        return
    
    try:
        with st.spinner("Saving image..."):
            image_path = save_uploaded_image(uploaded_file, "temp")
        
        with st.spinner("Analyzing screenshot..."):
            result = st.session_state.analyzer.analyze_image(
                image_path=image_path,
                temperature=st.session_state.temperature
            )
            
            st.session_state.analysis_result = result
            render_success_message("Analysis complete")
            
    except Exception as e:
        render_error_message(f"Analysis failed: {str(e)}")
        logger.error(f"Analysis error: {e}", exc_info=True)


def main():
    """Main application entry point"""
    # Initialize
    initialize_session_state()
    check_lm_studio_connection()
    
    # Render sidebar
    render_sidebar()
    
    # Main header
    st.title("PhishGuard")
    st.caption("AI-Powered Email Phishing Detection")
    
    # Check connection
    if not st.session_state.is_connected:
        st.error(
            "Cannot connect to LM Studio. Please ensure the API server is running on http://localhost:12345"
        )
        return
    
    # Main layout
    col_input, col_results = st.columns([1, 1], gap="large")
    
    # Left column - Input
    with col_input:
        st.markdown("## Input")
        
        tab_text, tab_image = st.tabs(["Text Analysis", "Image Analysis"])
        
        with tab_text:
            sender, recipient, subject, date, body = render_text_input_section()
            
            st.markdown("---")
            
            if st.button("Analyze Email", key="analyze_text", use_container_width=True):
                handle_text_analysis(sender, recipient, subject, date, body)
        
        with tab_image:
            uploaded_file = render_image_input_section()
            
            st.markdown("---")
            
            if st.button("Analyze Screenshot", key="analyze_image", use_container_width=True):
                handle_image_analysis(uploaded_file)
    
    # Right column - Results
    with col_results:
        st.markdown("## Results")
        
        if st.session_state.analysis_result:
            render_full_results(
                st.session_state.analysis_result,
                ground_truth=st.session_state.ground_truth
            )
        else:
            render_empty_state()


if __name__ == "__main__":
    main()
