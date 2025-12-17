"""
PhishGuard Phishing Analyzer
"""
import json
import logging
from typing import Dict, Any, Optional

from src.core.vlm_client import VLMClient
from src.core.prompts import SYSTEM_PROMPT, get_text_analysis_prompt, get_image_analysis_prompt
from src.models.schemas import AnalysisResult, EmailInput
from src.utils.validators import validate_text_input


logger = logging.getLogger(__name__)


class PhishingAnalyzer:
    """Main analyzer class for phishing detection"""
    
    def __init__(self, vlm_client: Optional[VLMClient] = None):
        """
        Initialize PhishingAnalyzer
        
        Args:
            vlm_client: Optional VLMClient instance (creates new one if not provided)
        """
        self.vlm_client = vlm_client or VLMClient()
        logger.info("PhishingAnalyzer initialized")
    
    def analyze_text(self, sender: str, subject: str, body: str,
                    recipient: Optional[str] = None, date: Optional[str] = None,
                    temperature: Optional[float] = None) -> AnalysisResult:
        """
        Analyze text-based email for phishing indicators
        
        Args:
            sender: Sender email address
            subject: Email subject line
            body: Email body content
            recipient: Optional recipient email address
            date: Optional email date
            temperature: Optional generation temperature
            
        Returns:
            AnalysisResult object with detection results
            
        Raises:
            ValueError: If input validation fails
            Exception: If analysis fails
        """
        # Validate input
        is_valid, error_msg = validate_text_input(sender, subject, body, recipient)
        if not is_valid:
            raise ValueError(f"Input validation failed: {error_msg}")
        
        try:
            # Generate user prompt
            user_prompt = get_text_analysis_prompt(
                sender=sender,
                subject=subject,
                body=body,
                recipient=recipient,
                date=date
            )
            
            # Call VLM
            logger.info("Starting text analysis...")
            response = self.vlm_client.analyze_text(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                temperature=temperature
            )
            
            # Check if response was truncated
            if response.get('finish_reason') == 'length':
                logger.error("❌ Model response was truncated! Increase LM_STUDIO_MAX_TOKENS to at least 2048")
                raise ValueError(
                    "Model response was truncated due to max_tokens limit. "
                    "Please increase LM_STUDIO_MAX_TOKENS in your .env file to at least 2048."
                )
            
            # Parse response
            result = self._parse_response(response['content'])
            
            logger.info(f"Text analysis complete: is_phishing={result.is_phishing}, confidence={result.confidence}")
            return result
            
        except Exception as e:
            logger.error(f"Text analysis failed: {e}")
            raise
    
    def analyze_image(self, image_path: str, temperature: Optional[float] = None) -> AnalysisResult:
        """
        Analyze email screenshot for phishing indicators
        
        Args:
            image_path: Path to email screenshot image
            temperature: Optional generation temperature
            
        Returns:
            AnalysisResult object with detection results
            
        Raises:
            FileNotFoundError: If image file doesn't exist
            Exception: If analysis fails
        """
        try:
            # Generate user prompt
            user_prompt = get_image_analysis_prompt()
            
            # Call VLM
            logger.info(f"Starting image analysis for: {image_path}")
            response = self.vlm_client.analyze_image(
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                image_path=image_path,
                temperature=temperature
            )
            
            # Check if response was truncated
            if response.get('finish_reason') == 'length':
                logger.error("❌ Model response was truncated! Increase LM_STUDIO_MAX_TOKENS to at least 2048")
                raise ValueError(
                    "Model response was truncated due to max_tokens limit. "
                    "Please increase LM_STUDIO_MAX_TOKENS in your .env file to at least 2048."
                )
            
            # Parse response
            result = self._parse_response(response['content'])
            
            logger.info(f"Image analysis complete: is_phishing={result.is_phishing}, confidence={result.confidence}")
            return result
            
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            raise
    
    def _parse_response(self, response_content: str) -> AnalysisResult:
        """
        Parse VLM response into AnalysisResult
        
        Args:
            response_content: Raw response content from VLM
            
        Returns:
            Parsed AnalysisResult object
            
        Raises:
            ValueError: If response parsing or validation fails
        """
        try:
            # Extract JSON from response
            json_data = self.vlm_client.extract_json_from_response(response_content)
            
            # Ensure required fields have defaults
            if 'indicators' not in json_data:
                json_data['indicators'] = []
            if 'recommendations' not in json_data:
                json_data['recommendations'] = []
            
            # Validate and create AnalysisResult
            result = AnalysisResult(**json_data)
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.error(f"Raw response (first 500 chars): {response_content[:500]}")
            raise ValueError(f"Failed to parse VLM response as JSON: {e}")
        
        except Exception as e:
            logger.error(f"Response validation failed: {e}")
            logger.error(f"Raw response (first 500 chars): {response_content[:500]}")
            raise ValueError(f"Failed to validate response data: {e}")
    
    def check_connection(self) -> bool:
        """
        Check if VLM service is available
        
        Returns:
            True if connection successful, False otherwise
        """
        return self.vlm_client.check_health()
    
    def analyze_from_email_input(self, email_input: EmailInput,
                                 temperature: Optional[float] = None) -> AnalysisResult:
        """
        Analyze email using EmailInput model
        
        Args:
            email_input: EmailInput object with email data
            temperature: Optional generation temperature
            
        Returns:
            AnalysisResult object with detection results
        """
        return self.analyze_text(
            sender=email_input.sender,
            subject=email_input.subject,
            body=email_input.body,
            recipient=email_input.recipient,
            date=email_input.date,
            temperature=temperature
        )

