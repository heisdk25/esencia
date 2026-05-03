"""
Document upload and analysis endpoints.
"""
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os

from app.services.document_service import DocumentService
from app.services.translation_service import TranslationService
from app.utils.file_validators import allowed_file

bp = Blueprint('documents', __name__, url_prefix='/api/documents')

@bp.route('/upload', methods=['POST'])
def upload_document():
    """Upload multiple documents for processing."""
    # Check if files are present in request
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    
    if not files or len(files) == 0:
        return jsonify({'error': 'No files selected'}), 400
    
    uploaded_files = []
    failed_files = []
    
    try:
        doc_service = DocumentService()
        
        for file in files:
            if file.filename == '':
                failed_files.append({
                    'filename': 'empty',
                    'error': 'No filename provided'
                })
                continue
            
            if not allowed_file(file.filename):
                failed_files.append({
                    'filename': file.filename,
                    'error': 'File type not allowed'
                })
                continue
            
            try:
                # Save file
                filename = secure_filename(file.filename)
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                
                # Handle duplicate filenames
                base_name, extension = os.path.splitext(filename)
                counter = 1
                while os.path.exists(filepath):
                    filename = f"{base_name}_{counter}{extension}"
                    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                    counter += 1
                
                file.save(filepath)
                
                # Process document
                result = doc_service.process_document(filepath)
                
                uploaded_files.append({
                    'filename': filename,
                    'document_id': result['document_id'],
                    'chunks': result.get('chunks', 0),
                    'status': 'success'
                })
                
            except Exception as e:
                failed_files.append({
                    'filename': file.filename,
                    'error': str(e)
                })
        
        # Prepare response
        response = {
            'message': f'Processed {len(uploaded_files)} of {len(files)} files',
            'uploaded': uploaded_files,
            'failed': failed_files,
            'summary': {
                'total': len(files),
                'successful': len(uploaded_files),
                'failed': len(failed_files)
            }
        }
        
        status_code = 201 if len(uploaded_files) > 0 else 400
        return jsonify(response), status_code
        
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/query', methods=['POST'])
def query_documents():
    """Query documents using RAG."""
    data = request.get_json()
    
    if not data or 'query' not in data:
        return jsonify({'error': 'Query text required'}), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.query(data['query'])
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/ask', methods=['POST'])
def ask_question():
    """
    Answer questions using RAG with context-aware modes.
    
    Request body:
    {
        "question": "What is...?",
        "mode": "research" or "exam" (default: "research"),
        "top_k": 5 (optional, number of context chunks)
    }
    """
    data = request.get_json()
    
    # Validate request
    if not data or 'question' not in data:
        return jsonify({'error': 'Question text required'}), 400
    
    question = data['question'].strip()
    if not question:
        return jsonify({'error': 'Question cannot be empty'}), 400
    
    # Get parameters
    mode = data.get('mode', 'research').lower()
    top_k = data.get('top_k', 5)
    
    # Validate mode
    if mode not in ['research', 'exam']:
        return jsonify({
            'error': 'Invalid mode. Must be "research" or "exam"'
        }), 400
    
    # Validate top_k
    if not isinstance(top_k, int) or top_k < 1 or top_k > 20:
        return jsonify({
            'error': 'top_k must be an integer between 1 and 20'
        }), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.ask(
            question=question,
            mode=mode,
            top_k=top_k
        )
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/summarize', methods=['POST'])
def summarize_documents():
    """
    Generate summary of documents using RAG and Gemini 2.5.
    
    Request body:
    {
        "mode": "research" or "exam" (default: "research"),
        "document_id": "optional-document-id" (optional)
    }
    """
    data = request.get_json() or {}
    
    # Get parameters
    mode = data.get('mode', 'research').lower()
    document_id = data.get('document_id')
    
    # Validate mode
    if mode not in ['research', 'exam']:
        return jsonify({
            'error': 'Invalid mode. Must be "research" or "exam"'
        }), 400
    
    # Validate document_id if provided
    if document_id and not isinstance(document_id, str):
        return jsonify({
            'error': 'document_id must be a string'
        }), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.summarize(
            mode=mode,
            document_id=document_id
        )
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/flowchart', methods=['POST'])
def generate_flowchart():
    """
    Generate Mermaid.js flowchart from document content.
    
    Request body:
    {
        "document_id": "optional-document-id" (optional),
        "max_nodes": 15 (optional, default: 15, max: 30)
    }
    """
    data = request.get_json() or {}
    
    # Get parameters
    document_id = data.get('document_id')
    max_nodes = data.get('max_nodes', 15)
    
    # Validate document_id if provided
    if document_id and not isinstance(document_id, str):
        return jsonify({
            'error': 'document_id must be a string'
        }), 400
    
    # Validate max_nodes
    if not isinstance(max_nodes, int) or max_nodes < 5 or max_nodes > 30:
        return jsonify({
            'error': 'max_nodes must be an integer between 5 and 30'
        }), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.generate_flowchart(
            document_id=document_id,
            max_nodes=max_nodes
        )
        
        # Check if there was an error
        if 'error' in result and result['error']:
            return jsonify(result), 400
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/quiz', methods=['POST'])
def generate_quiz():
    """
    Generate multiple-choice quiz questions from documents.
    
    Request body:
    {
        "document_id": "optional-document-id" (optional),
        "num_questions": 10 (optional, default: 10, range: 5-20)
    }
    """
    data = request.get_json() or {}
    
    # Get parameters
    document_id = data.get('document_id')
    num_questions = data.get('num_questions', 10)
    
    # Validate document_id if provided
    if document_id and not isinstance(document_id, str):
        return jsonify({
            'error': 'document_id must be a string'
        }), 400
    
    # Validate num_questions
    if not isinstance(num_questions, int) or num_questions < 5 or num_questions > 20:
        return jsonify({
            'error': 'num_questions must be an integer between 5 and 20'
        }), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.generate_quiz(
            document_id=document_id,
            num_questions=num_questions
        )
        
        # Check if there was an error
        if 'error' in result and result['error']:
            return jsonify(result), 400
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/flashcards', methods=['POST'])
def generate_flashcards():
    """
    Generate exam-oriented flashcards (Q&A pairs) from documents.
    
    Request body:
    {
        "document_id": "optional-document-id" (optional),
        "num_cards": 15 (optional, default: 15, range: 5-30)
    }
    """
    data = request.get_json() or {}
    
    # Get parameters
    document_id = data.get('document_id')
    num_cards = data.get('num_cards', 15)
    
    # Validate document_id if provided
    if document_id and not isinstance(document_id, str):
        return jsonify({
            'error': 'document_id must be a string'
        }), 400
    
    # Validate num_cards
    if not isinstance(num_cards, int) or num_cards < 5 or num_cards > 30:
        return jsonify({
            'error': 'num_cards must be an integer between 5 and 30'
        }), 400
    
    try:
        doc_service = DocumentService()
        result = doc_service.generate_flashcards(
            document_id=document_id,
            num_cards=num_cards
        )
        
        # Check if there was an error
        if 'error' in result and result['error']:
            return jsonify(result), 400
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@bp.route('/stats', methods=['GET'])
def get_stats():
    """Get vector store statistics."""
    try:
        doc_service = DocumentService()
        stats = doc_service.get_vector_store_stats()
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/translate', methods=['POST'])
def translate_text():
    """
    Translate text using Sarvam AI API.
    
    Request body:
    {
        "text": "Text to translate",
        "target_language": "hindi",
        "source_language": "english" (optional, default: "english"),
        "preserve_academic_tone": true (optional, default: true)
    }
    """
    data = request.get_json()
    
    # Validate request
    if not data or 'text' not in data:
        return jsonify({'error': 'Text to translate is required'}), 400
    
    if 'target_language' not in data:
        return jsonify({'error': 'Target language is required'}), 400
    
    text = data['text'].strip()
    if not text:
        return jsonify({'error': 'Text cannot be empty'}), 400
    
    target_language = data['target_language']
    source_language = data.get('source_language', 'english')
    preserve_academic_tone = data.get('preserve_academic_tone', True)
    
    try:
        translation_service = TranslationService()
        result = translation_service.translate(
            text=text,
            target_language=target_language,
            source_language=source_language,
            preserve_academic_tone=preserve_academic_tone
        )
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Translation error: {str(e)}'}), 500

@bp.route('/translate/languages', methods=['GET'])
def get_supported_languages():
    """Get list of supported languages for translation."""
    try:
        translation_service = TranslationService()
        result = translation_service.get_supported_languages()
        
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/translate/batch', methods=['POST'])
def batch_translate_text():
    """
    Translate multiple texts at once.
    
    Request body:
    {
        "texts": ["Text 1", "Text 2", ...],
        "target_language": "hindi",
        "source_language": "english" (optional)
    }
    """
    data = request.get_json()
    
    # Validate request
    if not data or 'texts' not in data:
        return jsonify({'error': 'Texts array is required'}), 400
    
    if not isinstance(data['texts'], list):
        return jsonify({'error': 'Texts must be an array'}), 400
    
    if 'target_language' not in data:
        return jsonify({'error': 'Target language is required'}), 400
    
    texts = data['texts']
    target_language = data['target_language']
    source_language = data.get('source_language', 'english')
    
    try:
        translation_service = TranslationService()
        result = translation_service.batch_translate(
            texts=texts,
            target_language=target_language,
            source_language=source_language
        )
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': f'Batch translation error: {str(e)}'}), 500

@bp.route('/<document_id>', methods=['DELETE'])
def delete_document(document_id):
    """Delete a document from the vector store."""
    try:
        doc_service = DocumentService()
        success = doc_service.delete_document(document_id)
        
        if success:
            return jsonify({
                'message': 'Document deleted successfully',
                'document_id': document_id
            }), 200
        else:
            return jsonify({
                'error': 'Document not found or already deleted',
                'document_id': document_id
            }), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
