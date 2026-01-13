"""Tests for web application."""

import pytest
from unittest.mock import Mock, patch
import json


@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    from web_app import app
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestWebApp:
    """Test cases for web application."""
    
    def test_index_route(self, client):
        """Test that index route returns 200."""
        response = client.get('/')
        assert response.status_code == 200
    
    def test_analyze_endpoint_requires_symbol(self, client):
        """Test that analyze endpoint requires symbol."""
        response = client.post('/analyze',
                              data=json.dumps({}),
                              content_type='application/json')
        assert response.status_code == 400
    
    def test_analyze_endpoint_accepts_valid_request(self, client):
        """Test that analyze endpoint accepts valid requests."""
        with patch('web_app.UniversalStockAnalyzer') as mock_analyzer:
            mock_analyzer.return_value.run_complete_analysis.return_value = True
            response = client.post('/analyze',
                                  data=json.dumps({'symbol': 'AAPL', 'period': '1mo'}),
                                  content_type='application/json')
            # Should return 200 and start analysis
            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'analysis_id' in data
    
    def test_status_endpoint(self, client):
        """Test status endpoint."""
        response = client.get('/status/TEST_1mo')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'status' in data
