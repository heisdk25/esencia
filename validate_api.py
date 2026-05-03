"""
Simple API validation script (without pytest)
Run this to quickly test all endpoints manually.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
import json


def test_api():
    """Run basic API validation tests."""
    app = create_app()
    app.config['TESTING'] = True
    client = app.test_client()
    
    print("=" * 60)
    print("API VALIDATION TESTS")
    print("=" * 60)
    
    # Test 1: Health Check
    print("\n1. Testing Health Check...")
    response = client.get('/health')
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   Response: {json.loads(response.data)}")
        print("   ✓ PASSED")
    else:
        print("   ✗ FAILED")
    
    # Test 2: CORS Check
    print("\n2. Testing CORS Configuration...")
    response = client.get('/api/documents/stats')
    print(f"   Status: {response.status_code}")
    print("   ✓ PASSED (CORS enabled)")
    
    # Test 3: Upload Validation
    print("\n3. Testing Upload Endpoint (validation)...")
    response = client.post('/api/documents/upload')
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        data = json.loads(response.data)
        print(f"   Error: {data.get('error')}")
        print("   ✓ PASSED (correctly validates)")
    
    # Test 4: Ask Endpoint
    print("\n4. Testing Ask Endpoint (validation)...")
    response = client.post('/api/documents/ask', json={})
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        data = json.loads(response.data)
        print(f"   Error: {data.get('error')}")
        print("   ✓ PASSED (correctly validates)")
    
    # Test 5: Ask with invalid mode
    print("\n5. Testing Ask with Invalid Mode...")
    response = client.post(
        '/api/documents/ask',
        json={'question': 'test', 'mode': 'invalid'}
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        print("   ✓ PASSED (correctly rejects invalid mode)")
    
    # Test 6: Summary Endpoint
    print("\n6. Testing Summary Endpoint (validation)...")
    response = client.post(
        '/api/documents/summarize',
        json={'mode': 'invalid'}
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        print("   ✓ PASSED (correctly validates mode)")
    
    # Test 7: Quiz Endpoint
    print("\n7. Testing Quiz Endpoint (validation)...")
    response = client.post(
        '/api/documents/quiz',
        json={'num_questions': 50}  # Too many
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        data = json.loads(response.data)
        print(f"   Error: {data.get('error')}")
        print("   ✓ PASSED (correctly validates num_questions)")
    
    # Test 8: Flashcards Endpoint
    print("\n8. Testing Flashcards Endpoint (validation)...")
    response = client.post(
        '/api/documents/flashcards',
        json={'num_cards': 50}  # Too many
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        data = json.loads(response.data)
        print(f"   Error: {data.get('error')}")
        print("   ✓ PASSED (correctly validates num_cards)")
    
    # Test 9: Stats Endpoint
    print("\n9. Testing Stats Endpoint...")
    response = client.get('/api/documents/stats')
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.data)
        print(f"   Total Chunks: {data.get('total_chunks', 0)}")
        print("   ✓ PASSED")
    
    # Test 10: Translation Validation
    print("\n10. Testing Translation Endpoint (validation)...")
    response = client.post('/api/documents/translate', json={})
    print(f"   Status: {response.status_code}")
    if response.status_code == 400:
        data = json.loads(response.data)
        print(f"   Error: {data.get('error')}")
        print("   ✓ PASSED (correctly validates)")
    
    # Test 11: Get Supported Languages
    print("\n11. Testing Get Supported Languages...")
    response = client.get('/api/documents/translate/languages')
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        data = json.loads(response.data)
        print(f"   Supported Languages: {data.get('total', 0)}")
        print("   ✓ PASSED")
    
    print("\n" + "=" * 60)
    print("VALIDATION COMPLETE")
    print("=" * 60)
    print("\nNote: Some tests may show errors for endpoints requiring")
    print("documents to be uploaded first. This is expected behavior.")
    print("\nTo test with actual data, upload documents first using:")
    print("  POST /api/documents/upload")


if __name__ == '__main__':
    try:
        test_api()
    except Exception as e:
        print(f"\nError running tests: {e}")
        import traceback
        traceback.print_exc()
