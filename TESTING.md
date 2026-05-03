# API Testing Guide

## Quick Validation

Run the simple validation script (no dependencies needed):
```bash
python validate_api.py
```

## Full Test Suite

Install test dependencies:
```bash
pip install pytest pytest-flask
```

Run all tests:
```bash
pytest test_api.py -v
```

Run specific test class:
```bash
pytest test_api.py::TestAskEndpoint -v
```

Run with coverage:
```bash
pytest test_api.py --cov=app --cov-report=html
```

## Manual Testing with cURL

### Upload Document
```bash
curl -X POST http://localhost:5000/api/documents/upload \
  -F "files=@document.pdf"
```

### Ask Question (Research Mode)
```bash
curl -X POST http://localhost:5000/api/documents/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is machine learning?", "mode": "research"}'
```

### Generate Summary (Exam Mode)
```bash
curl -X POST http://localhost:5000/api/documents/summarize \
  -H "Content-Type: application/json" \
  -d '{"mode": "exam"}'
```

### Generate Quiz
```bash
curl -X POST http://localhost:5000/api/documents/quiz \
  -H "Content-Type: application/json" \
  -d '{"num_questions": 5}'
```

### Generate Flashcards
```bash
curl -X POST http://localhost:5000/api/documents/flashcards \
  -H "Content-Type: application/json" \
  -d '{"num_cards": 10}'
```

### Translate Text
```bash
curl -X POST http://localhost:5000/api/documents/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World", "target_language": "hindi"}'
```

## Test Coverage

✅ Health Check
✅ CORS Configuration
✅ Document Upload (validation)
✅ Query/Ask Endpoints (both modes)
✅ Summary (research & exam modes)
✅ Quiz Generation (with validation)
✅ Flashcard Generation (with validation)
✅ Flowchart Generation
✅ Translation (single & batch)
✅ Stats Endpoint

## CORS Testing

Test CORS from browser console:
```javascript
fetch('http://localhost:5000/api/documents/stats')
  .then(r => r.json())
  .then(console.log)
```

All endpoints support CORS for cross-origin requests.
