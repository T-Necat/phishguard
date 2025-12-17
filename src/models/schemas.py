"""
Pydantic data models for PhishGuard
"""
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class Severity(str, Enum):
    """Severity levels for phishing indicators"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskLevel(str, Enum):
    """Overall risk level assessment"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Indicator(BaseModel):
    """Individual phishing indicator detected in email"""
    type: str = Field(..., description="Indicator category (e.g., sender_spoofing, suspicious_url)")
    description: str = Field(..., description="What was detected")
    severity: Severity = Field(..., description="Severity level of this indicator")
    evidence: str = Field(..., description="Specific evidence from the email")
    
    class Config:
        use_enum_values = True


class AnalysisResult(BaseModel):
    """Complete phishing analysis result"""
    is_phishing: bool = Field(..., description="True if phishing detected, False if legitimate")
    confidence: int = Field(..., ge=0, le=100, description="Confidence score 0-100")
    risk_level: RiskLevel = Field(..., description="Overall risk level assessment")
    indicators: List[Indicator] = Field(default_factory=list, description="List of detected indicators")
    explanation: str = Field(..., description="2-3 sentence summary of the analysis")
    recommendations: List[str] = Field(default_factory=list, description="Actionable steps for the user")
    attack_type: Optional[str] = Field(None, description="Primary attack category if phishing")
    targeted_brand: Optional[str] = Field(None, description="Impersonated brand if applicable")
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence_range(cls, v: int) -> int:
        """Ensure confidence is within valid range"""
        if not 0 <= v <= 100:
            raise ValueError("Confidence must be between 0 and 100")
        return v
    
    class Config:
        use_enum_values = True


class EmailInput(BaseModel):
    """Email text input data"""
    sender: str = Field(..., description="Sender email address")
    recipient: Optional[str] = Field(None, description="Recipient email address")
    subject: str = Field(..., description="Email subject line")
    body: str = Field(..., description="Email body content")
    date: Optional[str] = Field(None, description="Email date")
    
    @field_validator('sender', 'subject', 'body')
    @classmethod
    def validate_not_empty(cls, v: str) -> str:
        """Ensure required fields are not empty"""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()

