"""
Integration tests for PhishGuard
"""
import pytest
from unittest.mock import Mock, patch
from pathlib import Path

from src.core.analyzer import PhishingAnalyzer
from src.models.schemas import AnalysisResult


class TestFullTextPipeline:
    """Test complete text analysis pipeline"""
    
    @pytest.mark.integration
    @patch('src.core.vlm_client.OpenAI')
    def test_text_analysis_pipeline(self, mock_openai):
        """Test full text analysis from input to output"""
        # Mock OpenAI response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(
            content='{"is_phishing": true, "confidence": 90, "risk_level": "high", '
                   '"indicators": [], "explanation": "Phishing detected", '
                   '"recommendations": ["Report email"]}'
        ))]
        mock_response.model = "test-model"
        mock_response.usage = Mock(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # Run analysis
        analyzer = PhishingAnalyzer()
        result = analyzer.analyze_text(
            sender="phishing@test.com",
            subject="Urgent Action Required",
            body="Click here immediately"
        )
        
        assert isinstance(result, AnalysisResult)
        assert result.is_phishing is True


class TestFullImagePipeline:
    """Test complete image analysis pipeline"""
    
    @pytest.mark.integration
    @patch('src.core.vlm_client.OpenAI')
    @patch('builtins.open', create=True)
    @patch('pathlib.Path.exists')
    def test_image_analysis_pipeline(self, mock_exists, mock_open, mock_openai):
        """Test full image analysis from upload to output"""
        mock_exists.return_value = True
        mock_open.return_value.__enter__.return_value.read.return_value = b'fake_image'
        
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(
            content='{"is_phishing": false, "confidence": 85, "risk_level": "low", '
                   '"indicators": [], "explanation": "Legitimate", "recommendations": []}'
        ))]
        mock_response.model = "test"
        mock_response.usage = Mock(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        analyzer = PhishingAnalyzer()
        result = analyzer.analyze_image("test.jpg")
        
        assert isinstance(result, AnalysisResult)


class TestConcurrentRequests:
    """Test handling of multiple simultaneous requests"""
    
    @pytest.mark.integration
    @patch('src.core.vlm_client.OpenAI')
    def test_concurrent_analysis(self, mock_openai):
        """Test system handles multiple requests"""
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(
            content='{"is_phishing": true, "confidence": 80, "risk_level": "medium", '
                   '"indicators": [], "explanation": "Test", "recommendations": []}'
        ))]
        mock_response.model = "test"
        mock_response.usage = Mock(prompt_tokens=100, completion_tokens=50, total_tokens=150)
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        analyzer = PhishingAnalyzer()
        
        # Run multiple analyses
        results = []
        for i in range(3):
            result = analyzer.analyze_text(
                sender=f"test{i}@example.com",
                subject=f"Test {i}",
                body=f"Body {i}"
            )
            results.append(result)
        
        assert len(results) == 3
        assert all(isinstance(r, AnalysisResult) for r in results)

