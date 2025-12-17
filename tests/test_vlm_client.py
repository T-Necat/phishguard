"""
Unit tests for VLM Client
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock
import base64

from src.core.vlm_client import VLMClient


class TestVLMClientInitialization:
    """Tests for VLM client initialization"""
    
    def test_client_initialization_default(self):
        """Test client initializes with default settings"""
        client = VLMClient()
        
        assert client.base_url == "http://localhost:12345/v1"
        assert client.timeout == 120
        assert client.model_name == "qwen3-vl-30b-a3b-instruct"
    
    def test_client_initialization_custom(self):
        """Test client initializes with custom settings"""
        client = VLMClient(
            base_url="http://custom:8000/v1",
            timeout=60
        )
        
        assert client.base_url == "http://custom:8000/v1"
        assert client.timeout == 60


class TestHealthCheck:
    """Tests for connection health check"""
    
    @patch('requests.get')
    def test_health_check_success(self, mock_get):
        """Test successful health check"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response
        
        client = VLMClient()
        result = client.check_health()
        
        assert result is True
    
    @patch('requests.get')
    def test_health_check_failure(self, mock_get):
        """Test failed health check"""
        mock_get.side_effect = Exception("Connection refused")
        
        client = VLMClient()
        result = client.check_health()
        
        assert result is False


class TestTextAnalysis:
    """Tests for text analysis"""
    
    @patch('src.core.vlm_client.OpenAI')
    def test_analyze_text_success(self, mock_openai):
        """Test successful text analysis"""
        # Mock response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='{"test": "data"}'))]
        mock_response.model = "test-model"
        mock_response.usage = Mock(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150
        )
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # Test
        client = VLMClient()
        result = client.analyze_text(
            system_prompt="Test system prompt",
            user_prompt="Test user prompt"
        )
        
        assert 'content' in result
        assert 'usage' in result
        assert result['usage']['total_tokens'] == 150
    
    @patch('src.core.vlm_client.OpenAI')
    def test_analyze_text_with_temperature(self, mock_openai):
        """Test text analysis with custom temperature"""
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='{"test": "data"}'))]
        mock_response.model = "test-model"
        mock_response.usage = Mock(
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150
        )
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        client = VLMClient()
        result = client.analyze_text(
            system_prompt="Test",
            user_prompt="Test",
            temperature=0.5
        )
        
        # Verify temperature was passed
        call_args = mock_client.chat.completions.create.call_args
        assert call_args.kwargs['temperature'] == 0.5
    
    @patch('src.core.vlm_client.OpenAI')
    def test_analyze_text_failure(self, mock_openai):
        """Test text analysis failure handling"""
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_openai.return_value = mock_client
        
        client = VLMClient()
        
        with pytest.raises(Exception):
            client.analyze_text(
                system_prompt="Test",
                user_prompt="Test"
            )


class TestImageAnalysis:
    """Tests for image analysis"""
    
    @patch('src.core.vlm_client.OpenAI')
    @patch('builtins.open', create=True)
    @patch('pathlib.Path.exists')
    def test_analyze_image_success(self, mock_exists, mock_open, mock_openai):
        """Test successful image analysis"""
        # Mock file operations
        mock_exists.return_value = True
        mock_open.return_value.__enter__.return_value.read.return_value = b'fake_image_data'
        
        # Mock API response
        mock_response = Mock()
        mock_response.choices = [Mock(message=Mock(content='{"test": "data"}'))]
        mock_response.model = "test-model"
        mock_response.usage = Mock(
            prompt_tokens=200,
            completion_tokens=100,
            total_tokens=300
        )
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_openai.return_value = mock_client
        
        # Test
        client = VLMClient()
        result = client.analyze_image(
            system_prompt="Test system prompt",
            user_prompt="Test user prompt",
            image_path="test.jpg"
        )
        
        assert 'content' in result
        assert result['usage']['total_tokens'] == 300
    
    @patch('pathlib.Path.exists')
    def test_analyze_image_file_not_found(self, mock_exists):
        """Test image analysis with non-existent file"""
        mock_exists.return_value = False
        
        client = VLMClient()
        
        with pytest.raises(FileNotFoundError):
            client.analyze_image(
                system_prompt="Test",
                user_prompt="Test",
                image_path="nonexistent.jpg"
            )


class TestJSONExtraction:
    """Tests for JSON response extraction"""
    
    def test_extract_json_direct(self):
        """Test extracting direct JSON"""
        client = VLMClient()
        
        json_str = '{"key": "value", "number": 42}'
        result = client.extract_json_from_response(json_str)
        
        assert result['key'] == 'value'
        assert result['number'] == 42
    
    def test_extract_json_from_markdown(self):
        """Test extracting JSON from markdown code blocks"""
        client = VLMClient()
        
        markdown = '```json\n{"key": "value"}\n```'
        result = client.extract_json_from_response(markdown)
        
        assert result['key'] == 'value'
    
    def test_extract_json_from_plain_markdown(self):
        """Test extracting JSON from plain code blocks"""
        client = VLMClient()
        
        markdown = '```\n{"key": "value"}\n```'
        result = client.extract_json_from_response(markdown)
        
        assert result['key'] == 'value'
    
    def test_extract_json_invalid(self):
        """Test that invalid JSON raises error"""
        client = VLMClient()
        
        with pytest.raises(json.JSONDecodeError):
            client.extract_json_from_response("not valid json")


class TestImageEncoding:
    """Tests for image encoding"""
    
    @patch('builtins.open', create=True)
    @patch('pathlib.Path.exists')
    def test_encode_image_success(self, mock_exists, mock_open):
        """Test successful image encoding"""
        mock_exists.return_value = True
        mock_open.return_value.__enter__.return_value.read.return_value = b'test_data'
        
        client = VLMClient()
        result = client._encode_image("test.jpg")
        
        expected = base64.b64encode(b'test_data').decode('utf-8')
        assert result == expected
    
    @patch('pathlib.Path.exists')
    def test_encode_image_not_found(self, mock_exists):
        """Test encoding non-existent image"""
        mock_exists.return_value = False
        
        client = VLMClient()
        
        with pytest.raises(FileNotFoundError):
            client._encode_image("nonexistent.jpg")

