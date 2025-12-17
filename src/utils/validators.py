"""
Input validation utilities for PhishGuard
"""
import re
from typing import Tuple, Optional


def validate_email_address(email: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email address format
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email or not email.strip():
        return False, "Email address cannot be empty"
    
    email = email.strip()
    
    # Basic email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(pattern, email):
        return False, "Invalid email address format"
    
    return True, None


def validate_subject(subject: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email subject line
    
    Args:
        subject: Email subject to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not subject or not subject.strip():
        return False, "Subject line cannot be empty"
    
    subject = subject.strip()
    
    if len(subject) > 500:
        return False, "Subject line is too long (max 500 characters)"
    
    return True, None


def validate_body(body: str) -> Tuple[bool, Optional[str]]:
    """
    Validate email body content
    
    Args:
        body: Email body to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not body or not body.strip():
        return False, "Email body cannot be empty"
    
    body = body.strip()
    
    if len(body) < 10:
        return False, "Email body is too short (minimum 10 characters)"
    
    if len(body) > 50000:
        return False, "Email body is too long (max 50,000 characters)"
    
    return True, None


def validate_text_input(sender: str, subject: str, body: str, 
                       recipient: Optional[str] = None) -> Tuple[bool, Optional[str]]:
    """
    Validate all text input fields
    
    Args:
        sender: Sender email address
        subject: Email subject line
        body: Email body content
        recipient: Optional recipient email address
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Validate sender
    is_valid, error = validate_email_address(sender)
    if not is_valid:
        return False, f"Sender: {error}"
    
    # Validate recipient if provided
    if recipient:
        is_valid, error = validate_email_address(recipient)
        if not is_valid:
            return False, f"Recipient: {error}"
    
    # Validate subject
    is_valid, error = validate_subject(subject)
    if not is_valid:
        return False, error
    
    # Validate body
    is_valid, error = validate_body(body)
    if not is_valid:
        return False, error
    
    return True, None


def validate_image_file(file_name: str, file_size: int, 
                       max_size_mb: int = 10) -> Tuple[bool, Optional[str]]:
    """
    Validate uploaded image file
    
    Args:
        file_name: Name of uploaded file
        file_size: Size of file in bytes
        max_size_mb: Maximum allowed size in MB
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file_name:
        return False, "No file selected"
    
    # Check file extension
    allowed_extensions = ['.png', '.jpg', '.jpeg']
    file_ext = '.' + file_name.lower().split('.')[-1] if '.' in file_name else ''
    
    if file_ext not in allowed_extensions:
        return False, f"Invalid file format. Allowed: {', '.join(allowed_extensions)}"
    
    # Check file size
    size_mb = file_size / (1024 * 1024)
    if size_mb > max_size_mb:
        return False, f"File too large. Maximum size: {max_size_mb}MB"
    
    return True, None


def sanitize_input(text: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize text input by removing potentially harmful content
    
    Args:
        text: Input text to sanitize
        max_length: Optional maximum length
        
    Returns:
        Sanitized text
    """
    if not text:
        return ""
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    # Truncate if necessary
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text

