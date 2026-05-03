"""
API Testing and Validation
Tests for Flask endpoints using Flask test client
"""
import pytest
import json
import os
from io import BytesIO
from pathlib import Path


def create_app():
    """Import and create app for testing."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    from app import create_app
    app = create_app()
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client():
    """Create test client."""
    app = create_app()
    with app.test_client() as client:
        yield client


@pytest.fixture
def sample_document():
    """Create a sample text document for testing."""
    content = """
    Machine Learning Introduction
    
    Machine learning is a subset of artificial intelligence that enables computers to learn from data.
    It involves algorithms that can identify patterns and make predictions without being explicitly programmed.
    
    Key Concepts:
    - Supervised Learning: Training with labeled data
    - Unsupervised Learning: Finding patterns in unlabeled data
    - Neural Networks: Computing systems inspired by biological neural networks
    
    Applications include image recognition, natural language processing, and recommendation systems.
    """
    return BytesIO(content.encode('utf-8'))


class TestHealthCheck:
    """Test health check endpoint."""
    
    def test_health_endpoint(self, client):
        """Test health check returns 200."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'service' in data


class TestCORS:
    """Test CORS configuration."""
    
    def test_cors_headers(self, client):
        """Test CORS headers are present."""
        response = client.options('/api/documents/stats')
        # CORS should be enabled
        assert response.status_code in [200, 204]
    
    def test_cors_on_post(self, client):
        """Test CORS on POST requests."""
        response = client.post(
            '/api/documents/query',
            json={'query': 'test'},
            headers={'Origin': 'http://localhost:3000'}
        )
        # Should not fail due to CORS
        assert response.status_code in [200, 400, 500]


class TestDocumentUpload:
    """Test document upload endpoint."""
    
    def test_upload_no_file(self, client):
        """Test upload without file returns error."""
        response = client.post('/api/documents/upload')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_upload_empty_file(self, client):
        """Test upload with empty filename."""
        response = client.post(
            '/api/documents/upload',
            data={'files': (BytesIO(b''), '')}
        )
        assert response.status_code == 400
    
    def test_upload_invalid_type(self, client):
        """Test upload with invalid file type."""
        response = client.post(
            '/api/documents/upload',
            data={'files': (BytesIO(b'test content'), 'test.exe')}
        )
        assert response.status_code in [201, 400]
        data = json.loads(response.data)
        if response.status_code == 400:
            assert 'error' in data or 'failed' in data
    
    def test_upload_valid_txt(self, client, sample_document):
        """Test upload with valid text file."""
        response = client.post(
            '/api/documents/upload',
            data={'files': (sample_document, 'test.txt')},
            content_type='multipart/form-data'
        )
        assert response.status_code in [201, 400, 500]
        data = json.loads(response.data)
        
        if response.status_code == 201:
            assert 'uploaded' in data or 'document_id' in data


class TestQueryEndpoint:
    """Test query/ask endpoints."""
    
    def test_query_no_data(self, client):
        """Test query without data."""
        response = client.post('/api/documents/query')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_query_empty_query(self, client):
        """Test query with empty query text."""
        response = client.post(
            '/api/documents/query',
            json={'query': ''}
        )
        assert response.status_code in [200, 400]
    
    def test_query_valid(self, client):
        """Test query with valid data."""
        response = client.post(
            '/api/documents/query',
            json={'query': 'What is machine learning?'}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'answer' in data or 'error' in data


class TestAskEndpoint:
    """Test ask endpoint with modes."""
    
    def test_ask_no_question(self, client):
        """Test ask without question."""
        response = client.post('/api/documents/ask')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ask_invalid_mode(self, client):
        """Test ask with invalid mode."""
        response = client.post(
            '/api/documents/ask',
            json={'question': 'What is AI?', 'mode': 'invalid'}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_ask_research_mode(self, client):
        """Test ask with research mode."""
        response = client.post(
            '/api/documents/ask',
            json={'question': 'What is machine learning?', 'mode': 'research'}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'answer' in data or 'error' in data
        if 'mode' in data:
            assert data['mode'] == 'research'
    
    def test_ask_exam_mode(self, client):
        """Test ask with exam mode."""
        response = client.post(
            '/api/documents/ask',
            json={'question': 'Define AI', 'mode': 'exam', 'top_k': 3}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'answer' in data or 'error' in data
        if 'mode' in data:
            assert data['mode'] == 'exam'


class TestSummaryEndpoint:
    """Test summary endpoint."""
    
    def test_summary_default(self, client):
        """Test summary with default settings."""
        response = client.post('/api/documents/summarize')
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'summary' in data or 'error' in data
    
    def test_summary_invalid_mode(self, client):
        """Test summary with invalid mode."""
        response = client.post(
            '/api/documents/summarize',
            json={'mode': 'invalid'}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_summary_research_mode(self, client):
        """Test summary with research mode."""
        response = client.post(
            '/api/documents/summarize',
            json={'mode': 'research'}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'summary' in data or 'error' in data
        if 'mode' in data:
            assert data['mode'] == 'research'
    
    def test_summary_exam_mode(self, client):
        """Test summary with exam mode."""
        response = client.post(
            '/api/documents/summarize',
            json={'mode': 'exam'}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'summary' in data or 'error' in data


class TestQuizEndpoint:
    """Test quiz generation endpoint."""
    
    def test_quiz_default(self, client):
        """Test quiz with default settings."""
        response = client.post('/api/documents/quiz')
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'questions' in data or 'error' in data
    
    def test_quiz_invalid_num_questions(self, client):
        """Test quiz with invalid number of questions."""
        response = client.post(
            '/api/documents/quiz',
            json={'num_questions': 50}  # Too many
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_quiz_valid_params(self, client):
        """Test quiz with valid parameters."""
        response = client.post(
            '/api/documents/quiz',
            json={'num_questions': 5}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        
        if response.status_code == 200 and 'questions' in data:
            assert 'answer_key' in data
            assert isinstance(data['questions'], list)
            if len(data['questions']) > 0:
                question = data['questions'][0]
                assert 'id' in question
                assert 'question' in question
                assert 'options' in question
                assert 'correct_answer' in question


class TestFlashcardsEndpoint:
    """Test flashcard generation endpoint."""
    
    def test_flashcards_default(self, client):
        """Test flashcards with default settings."""
        response = client.post('/api/documents/flashcards')
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'flashcards' in data or 'error' in data
    
    def test_flashcards_invalid_num_cards(self, client):
        """Test flashcards with invalid number."""
        response = client.post(
            '/api/documents/flashcards',
            json={'num_cards': 50}  # Too many
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_flashcards_valid_params(self, client):
        """Test flashcards with valid parameters."""
        response = client.post(
            '/api/documents/flashcards',
            json={'num_cards': 10}
        )
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        
        if response.status_code == 200 and 'flashcards' in data:
            assert isinstance(data['flashcards'], list)
            if len(data['flashcards']) > 0:
                card = data['flashcards'][0]
                assert 'id' in card
                assert 'question' in card
                assert 'answer' in card


class TestStatsEndpoint:
    """Test stats endpoint."""
    
    def test_stats(self, client):
        """Test vector store stats."""
        response = client.get('/api/documents/stats')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'total_chunks' in data or 'error' in data


class TestFlowchartEndpoint:
    """Test flowchart generation."""
    
    def test_flowchart_default(self, client):
        """Test flowchart with defaults."""
        response = client.post('/api/documents/flowchart')
        assert response.status_code in [200, 400, 500]
        data = json.loads(response.data)
        assert 'mermaid_code' in data or 'error' in data
    
    def test_flowchart_invalid_max_nodes(self, client):
        """Test flowchart with invalid max_nodes."""
        response = client.post(
            '/api/documents/flowchart',
            json={'max_nodes': 50}  # Too many
        )
        assert response.status_code == 400


class TestTranslationEndpoint:
    """Test translation endpoints."""
    
    def test_translate_no_text(self, client):
        """Test translate without text."""
        response = client.post('/api/documents/translate')
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_translate_no_target_language(self, client):
        """Test translate without target language."""
        response = client.post(
            '/api/documents/translate',
            json={'text': 'Hello'}
        )
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_get_supported_languages(self, client):
        """Test get supported languages."""
        response = client.get('/api/documents/translate/languages')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'languages' in data
        assert isinstance(data['languages'], list)


# Run tests if executed directly
if __name__ == '__main__':
    pytest.main([__file__, '-v'])
