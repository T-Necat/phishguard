"""
Unit tests for Pydantic schemas
"""
import pytest
from pydantic import ValidationError

from src.models.schemas import (
    Severity, RiskLevel, Indicator, AnalysisResult, EmailInput
)


class TestSeverityEnum:
    """Tests for Severity enum"""
    
    def test_severity_enum_values(self):
        """Test that Severity enum accepts valid values"""
        assert Severity.LOW == "low"
        assert Severity.MEDIUM == "medium"
        assert Severity.HIGH == "high"
        assert Severity.CRITICAL == "critical"
    
    def test_severity_enum_invalid(self):
        """Test that invalid severity values raise error"""
        with pytest.raises(ValueError):
            Severity("invalid")


class TestRiskLevelEnum:
    """Tests for RiskLevel enum"""
    
    def test_risk_level_enum_values(self):
        """Test that RiskLevel enum accepts valid values"""
        assert RiskLevel.LOW == "low"
        assert RiskLevel.MEDIUM == "medium"
        assert RiskLevel.HIGH == "high"
        assert RiskLevel.CRITICAL == "critical"


class TestIndicator:
    """Tests for Indicator schema"""
    
    def test_indicator_valid_data(self):
        """Test Indicator with valid data"""
        indicator = Indicator(
            type="sender_spoofing",
            description="Suspicious sender domain",
            severity=Severity.HIGH,
            evidence="sender@malicious.com"
        )
        
        assert indicator.type == "sender_spoofing"
        assert indicator.severity == Severity.HIGH
    
    def test_indicator_missing_required_field(self):
        """Test that missing required fields raise error"""
        with pytest.raises(ValidationError):
            Indicator(
                type="test",
                description="test"
                # Missing severity and evidence
            )
    
    def test_indicator_json_serialization(self):
        """Test Indicator JSON serialization"""
        indicator = Indicator(
            type="suspicious_url",
            description="URL points to phishing site",
            severity=Severity.CRITICAL,
            evidence="http://phishing.com"
        )
        
        json_str = indicator.model_dump_json()
        assert "suspicious_url" in json_str
        assert "critical" in json_str


class TestAnalysisResult:
    """Tests for AnalysisResult schema"""
    
    def test_analysis_result_valid_phishing(self):
        """Test AnalysisResult with valid phishing data"""
        result = AnalysisResult(
            is_phishing=True,
            confidence=95,
            risk_level=RiskLevel.HIGH,
            indicators=[
                Indicator(
                    type="sender_spoofing",
                    description="Domain spoofing detected",
                    severity=Severity.HIGH,
                    evidence="paypa1.com"
                )
            ],
            explanation="This email exhibits clear phishing indicators.",
            recommendations=["Do not click any links", "Report as phishing"],
            attack_type="Credential Harvesting",
            targeted_brand="PayPal"
        )
        
        assert result.is_phishing is True
        assert result.confidence == 95
        assert result.risk_level == RiskLevel.HIGH
        assert len(result.indicators) == 1
        assert result.attack_type == "Credential Harvesting"
    
    def test_analysis_result_valid_legitimate(self):
        """Test AnalysisResult with valid legitimate data"""
        result = AnalysisResult(
            is_phishing=False,
            confidence=88,
            risk_level=RiskLevel.LOW,
            indicators=[],
            explanation="Email appears legitimate with no suspicious indicators.",
            recommendations=["Email appears safe"]
        )
        
        assert result.is_phishing is False
        assert result.attack_type is None
        assert result.targeted_brand is None
    
    def test_confidence_range_validation(self):
        """Test that confidence must be 0-100"""
        with pytest.raises(ValidationError):
            AnalysisResult(
                is_phishing=True,
                confidence=150,  # Invalid
                risk_level=RiskLevel.HIGH,
                explanation="Test",
                recommendations=[]
            )
        
        with pytest.raises(ValidationError):
            AnalysisResult(
                is_phishing=True,
                confidence=-10,  # Invalid
                risk_level=RiskLevel.HIGH,
                explanation="Test",
                recommendations=[]
            )
    
    def test_confidence_valid_range(self):
        """Test valid confidence values"""
        for conf in [0, 50, 100]:
            result = AnalysisResult(
                is_phishing=True,
                confidence=conf,
                risk_level=RiskLevel.MEDIUM,
                explanation="Test",
                recommendations=[]
            )
            assert result.confidence == conf
    
    def test_analysis_result_json_serialization(self):
        """Test AnalysisResult JSON serialization"""
        result = AnalysisResult(
            is_phishing=True,
            confidence=92,
            risk_level=RiskLevel.CRITICAL,
            indicators=[],
            explanation="Phishing detected",
            recommendations=["Report immediately"],
            attack_type="Brand Impersonation",
            targeted_brand="Amazon"
        )
        
        json_data = result.model_dump()
        assert json_data['is_phishing'] is True
        assert json_data['confidence'] == 92
        assert json_data['risk_level'] == 'critical'


class TestEmailInput:
    """Tests for EmailInput schema"""
    
    def test_email_input_valid(self):
        """Test EmailInput with valid data"""
        email = EmailInput(
            sender="test@example.com",
            recipient="user@example.com",
            subject="Test Subject",
            body="Test email body content",
            date="2024-12-17"
        )
        
        assert email.sender == "test@example.com"
        assert email.subject == "Test Subject"
    
    def test_email_input_required_fields(self):
        """Test that required fields cannot be empty"""
        with pytest.raises(ValidationError):
            EmailInput(
                sender="",  # Empty
                subject="Test",
                body="Body"
            )
    
    def test_email_input_optional_fields(self):
        """Test that optional fields can be None"""
        email = EmailInput(
            sender="test@example.com",
            subject="Subject",
            body="Body"
        )
        
        assert email.recipient is None
        assert email.date is None
    
    def test_email_input_whitespace_stripping(self):
        """Test that whitespace is stripped from inputs"""
        email = EmailInput(
            sender="  test@example.com  ",
            subject="  Subject  ",
            body="  Body  "
        )
        
        assert email.sender == "test@example.com"
        assert email.subject == "Subject"
        assert email.body == "Body"

