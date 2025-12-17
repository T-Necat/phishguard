"""
Unit tests for UI components
"""
import pytest
from unittest.mock import Mock, patch

from src.models.schemas import AnalysisResult, Indicator, RiskLevel, Severity


class TestRiskBadge:
    """Tests for risk badge rendering"""
    
    @patch('streamlit.markdown')
    def test_risk_badge_critical(self, mock_markdown):
        """Test critical risk badge renders correctly"""
        from src.ui.components import render_risk_badge
        
        render_risk_badge(RiskLevel.CRITICAL, True)
        
        # Verify markdown was called
        assert mock_markdown.called
        call_args = str(mock_markdown.call_args)
        assert 'CRITICAL' in call_args or 'critical' in call_args


class TestConfidenceBar:
    """Tests for confidence bar display"""
    
    @patch('streamlit.markdown')
    @patch('streamlit.progress')
    def test_confidence_bar_display(self, mock_progress, mock_markdown):
        """Test confidence bar displays correctly"""
        from src.ui.components import render_confidence_bar
        
        render_confidence_bar(85)
        
        # Verify progress bar was called with correct value
        mock_progress.assert_called_once_with(0.85)


class TestIndicatorList:
    """Tests for indicator list grouping"""
    
    @patch('streamlit.subheader')
    @patch('streamlit.info')
    def test_empty_indicators(self, mock_info, mock_subheader):
        """Test empty indicator list shows info message"""
        from src.ui.components import render_indicators
        
        render_indicators([])
        
        mock_info.assert_called_once()


class TestRecommendations:
    """Tests for recommendation formatting"""
    
    @patch('streamlit.subheader')
    @patch('streamlit.markdown')
    def test_recommendations_display(self, mock_markdown, mock_subheader):
        """Test recommendations render as numbered list"""
        from src.ui.components import render_recommendations
        
        recommendations = ["Action 1", "Action 2", "Action 3"]
        render_recommendations(recommendations)
        
        assert mock_markdown.call_count >= len(recommendations)

