"""
Unit tests for PhishingAnalyzer
"""
import pytest
from unittest.mock import Mock, patch

from src.core.analyzer import PhishingAnalyzer
from src.models.schemas import AnalysisResult, RiskLevel


class TestAnalyzerInitialization:
    """Tests for analyzer initialization"""
    
    def test_analyzer_init_default(self):
        """Test analyzer initializes with default VLM client"""
        analyzer = PhishingAnalyzer()
        assert analyzer.vlm_client is not None
    
    def test_analyzer_init_custom_client(self):
        """Test analyzer accepts custom VLM client"""
        mock_client = Mock()
        analyzer = PhishingAnalyzer(vlm_client=mock_client)
        assert analyzer.vlm_client == mock_client


class TestTextAnalysis:
    """Tests for text-based analysis"""
    
    @patch('src.core.analyzer.VLMClient')
    def test_analyze_text_success(self, mock_vlm):
        """Test successful text analysis"""
        mock_response = {
            'content': '{"is_phishing": true, "confidence": 95, "risk_level": "high", '
                      '"indicators": [], "explanation": "Test", "recommendations": []}'
        }
        mock_vlm.return_value.analyze_text.return_value = mock_response
        mock_vlm.return_value.extract_json_from_response.return_value = {
            "is_phishing": True,
            "confidence": 95,
            "risk_level": "high",
            "indicators": [],
            "explanation": "Test phishing",
            "recommendations": []
        }
        
        analyzer = PhishingAnalyzer(vlm_client=mock_vlm.return_value)
        result = analyzer.analyze_text(
            sender="phish@evil.com",
            subject="Urgent",
            body="Click here now"
        )
        
        assert isinstance(result, AnalysisResult)
        assert result.is_phishing is True


class TestImageAnalysis:
    """Tests for image-based analysis"""
    
    @patch('src.core.analyzer.VLMClient')
    def test_analyze_image_success(self, mock_vlm):
        """Test successful image analysis"""
        mock_response = {
            'content': '{"is_phishing": false, "confidence": 85, "risk_level": "low", '
                      '"indicators": [], "explanation": "Legitimate", "recommendations": []}'
        }
        mock_vlm.return_value.analyze_image.return_value = mock_response
        mock_vlm.return_value.extract_json_from_response.return_value = {
            "is_phishing": False,
            "confidence": 85,
            "risk_level": "low",
            "indicators": [],
            "explanation": "Legitimate email",
            "recommendations": []
        }
        
        analyzer = PhishingAnalyzer(vlm_client=mock_vlm.return_value)
        result = analyzer.analyze_image("test.jpg")
        
        assert isinstance(result, AnalysisResult)


class TestInputValidation:
    """Tests for input validation"""
    
    def test_empty_sender_raises_error(self):
        """Test that empty sender raises ValueError"""
        analyzer = PhishingAnalyzer()
        
        with pytest.raises(ValueError):
            analyzer.analyze_text(
                sender="",
                subject="Test",
                body="Test body"
            )

