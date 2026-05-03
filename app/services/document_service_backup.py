"""
Document processing and RAG service using Google Gemini 2.5 and FAISS.
"""
import os
import uuid
from typing import Dict, List, Optional
from pathlib import Path

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA

from app.services.text_extractor import TextExtractor
from app.services.vector_store import VectorStoreService


class DocumentService:
    """Service for document processing and RAG operations using Gemini 2.5."""
    
    def __init__(self):
        """Initialize document service with Gemini embeddings and FAISS."""
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        # Initialize text extractor
        self.text_extractor = TextExtractor()
        
        # Initialize vector store service
        self.vector_store_service = VectorStoreService(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Initialize Gemini LLM (free tier: gemini-2.0-flash-exp)
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash-exp",
            google_api_key=self.api_key,
            temperature=0.7
        )
    
    def _load_vector_store(self) -> Optional[FAISS]:
        """Load existing FAISS vector store if available."""
        vector_path = Path(self.vector_store_path)
        index_file = vector_path / "index.faiss"
        
        if index_file.exists():
            try:
                return FAISS.load_local(
                    str(vector_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
    
    def process_document(self, filepath: str) -> Dict:
        """
        Process uploaded document and store in FAISS vector database.
        
        Args:
            filepath: Path to uploaded document
            
        Returns:
            Dictionary with document ID and processing status
        """
        document_id = str(uuid.uuid4())
        filename = Path(filepath).name
        
        try:
            # Extract text from document using TextExtractor service
            text = self.text_extractor.extract_text(filepath)
            
            if not text.strip():
                raise ValueError("No text extracted from document")
            
            # Get extraction statistics
            stats = self.text_extractor.get_extraction_stats(filepath)
            
            # Add document to vector store with metadata
            chunks_added = self.vector_store_service.add_documents(
                text=text,
                document_id=document_id,
                filename=filename,
                additional_metadata={
                    'file_type': stats['file_type'],
                    'word_count': stats['word_count'],
                    'character_count': stats['character_count']
                }
            processing document: {str(e)}")
    
    def query(self, query_text: str, top_k: int = 5) -> Dict:
        """
        Query documents using RAG with Gemini 2.5.
        
        Args:
            query_text: User query
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Dictionary with answer and sources
        """
        if self.vector_store is None:
            return {
                'answer': 'No documents have been uploaded yet. Please upload documents first.',
                'sources': []
            }
        
        try:
            # Create retrieval QA chain
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vector_store.as_retriever(
                    search_kwargs={"k": top_k}
                ),
                return_souchunks_added,
                'word_count': stats['word_count'],
                'character_count': stats['character_count'],
                'status': 'processed'
            }
        except Exception as e:
            # Clear cached text on error
            self.text_extractor.clear_cache(filepath)
            raise Exception(f"Error processing document: {str(e)}")
    
    def query(self, query_text: str, top_k: int = 5) -> Dict:
        """
        Query documents using RAG with Gemini 2.5.
        
        Args:
            query_text: User query
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Dictionary with answer and sources
        """
        if self.vector_store_service.vector_store is None:
            return {
                'answer': 'No documents have been uploaded yet. Please upload documents first.',
                'sources': []
            }
        
        try:
            # Get retriever from vector store service
            retriever = self.vector_store_service.get_retriever(
                search_kwargs={"k": top_k}
            )
            
            # Create retrieval QA chain
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=retriever,
                return_source_documents=True
            )
            
            # Execute query
            result = qa_chain({"query": query_text})
            
            # Extract sources
            sources = []
            for doc in result.get('source_documents', []):
                sources.append({
                    'filename': doc.metadata.get('filename', 'Unknown'),
                    'document_id': doc.metadata.get('document_id', 'Unknown'),
                    'chunk_index': doc.metadata.get('chunk_index', 0),
                    'content': doc.page_content[:200] + '...' if len(doc.page_content) > 200 else doc.page_content
                })
            
            return {
                'answer': result['result'],
                'sources': sources,
                'query': query_text
            }
        except Exception as e:
            raise Exception(f"Error querying documents: {str(e)}")
    
    def ask(self, question: str, mode: str = "research", top_k: int = 5) -> Dict:
        """
        Answer questions using RAG with context-aware modes.
        
        Args:
            question: User question
            mode: Answer mode - 'research' (detailed) or 'exam' (concise, direct)
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Dictionary with answer, confidence, and sources
        """
        if self.vector_store_service.vector_store is None:
            return {
                'answer': 'No documents have been uploaded yet. Please upload documents first.',
                'sources': [],
                'mode': mode,
                'confidence': 'none'
            }
        
        # Validate mode
        if mode not in ['research', 'exam']:
            raise ValueError("Mode must be 'research' or 'exam'")
        
        try:
            # Retrieve relevant documents
            relevant_docs = self.vector_store_service.similarity_search_with_scores(
                query=question,
                k=top_k
            )
            
            if not relevant_docs:
                return {
                    'answer': 'No relevant information found in the uploaded documents.',
                    'sources': [],
                    'mode': mode,
                    'confidence': 'none'
                }
            
            # Build context from retrieved documents
            context_parts = []
            sources = []
            
            for idx, (doc, score) in enumerate(relevant_docs, 1):
                context_parts.append(f"[Context {idx}]\n{doc.page_content}")
                sources.append({
                    'filename': doc.metadata.get('filename', 'Unknown'),
                    'document_id': doc.metadata.get('document_id', 'Unknown'),
                    'chunk_index': doc.metadata.get('chunk_index', 0),
                    'relevance_score': float(score),
                    'preview': doc.page_content[:150] + '...' if len(doc.page_content) > 150 else doc.page_content
                })
            
            context = "\n\n".join(context_parts)
            
            # Create mode-specific prompts
            if mode == "research":
                system_prompt = """You are a research assistant analyzing documents. Provide detailed, comprehensive answers based ONLY on the given context.

Instructions:
- Answer thoroughly with explanations and supporting details
- Reference specific parts of the context when relevant
- If the context doesn't contain enough information, clearly state what's missing
- Maintain an academic, analytical tone
- Cite evidence from the provided context
- NEVER make up information not present in the context"""

                user_prompt = f"""Context from documents:
{context}

Question: {question}

Provide a detailed research-oriented answer based ONLY on the context above."""

            else:  # exam mode
                system_prompt = """You are an exam assistant providing precise, concise answers. Answer based ONLY on the given context.

Instructions:
- Provide direct, clear answers without unnecessary elaboration
- Be precise and to-the-point
- Use bullet points or numbered lists when appropriate
- Focus on key facts and concepts
- If the answer isn't in the context, clearly state "Information not found in provided documents"
- NEVER make up information not present in the context"""

                user_prompt = f"""Context from documents:
{context}

Question: {question}

Provide a concise, exam-style answer based ONLY on the context above."""

            # Generate answer using Gemini
            from langchain.prompts import ChatPromptTemplate
            from langchain.schema import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            answer = response.content
            
            # Estimate confidence based on relevance scores
            avg_score = sum(score for _, score in relevant_docs) / len(relevant_docs)
            if avg_score < 0.5:
                confidence = "high"
            elif avg_score < 1.0:
                confidence = "medium"
            else:
                confidence = "low"
            
            return {
                'answer': answer,
                'sources': sources,
                'mode': mode,
                'confidence': confidence,
                'question': question,
                'context_chunks_used': len(relevant_docs)
            }
            
        except Exception as e:
            raise Exception(f"Error answering question: {str(e)}")
    
    def summarize(self, mode: str = "research", document_id: Optional[str] = None) -> Dict:
        """
        Generate summary of documents using Gemini 2.5.
        
        Args:
            mode: Summary mode - 'research' (structured) or 'exam' (bullet points)
            document_id: Optional specific document ID to summarize, or None for all documents
            
        Returns:
            Dictionary with summary and metadata
        """
        if self.vector_store_service.vector_store is None:
            return {
                'summary': 'No documents have been uploaded yet. Please upload documents first.',
                'mode': mode,
                'document_count': 0
            }
        
        # Validate mode
        if mode not in ['research', 'exam']:
            raise ValueError("Mode must be 'research' or 'exam'")
        
        try:
            # Get all relevant documents or filter by document_id
            if document_id:
                # Search for specific document with a generic query
                all_docs = self.vector_store_service.similarity_search(
                    query="summary overview",
                    k=100,
                    filter_dict={'document_id': document_id}
                )
                if not all_docs:
                    return {
                        'summary': f'Document with ID {document_id} not found.',
                        'mode': mode,
                        'document_count': 0
                    }
            else:
                # Get sample of documents for overall summary
                all_docs = self.vector_store_service.similarity_search(
                    query="summary overview main topics key points",
                    k=20  # Limit to avoid token limits
                )
            
            if not all_docs:
                return {
                    'summary': 'No documents available to summarize.',
                    'mode': mode,
                    'document_count': 0
                }
            
            # Build consolidated context
            context_parts = []
            unique_files = set()
            
            for doc in all_docs:
                context_parts.append(doc.page_content)
                unique_files.add(doc.metadata.get('filename', 'Unknown'))
            
            context = "\n\n".join(context_parts)
            
            # Create mode-specific prompts
            if mode == "research":
                system_prompt = """You are an academic research assistant specializing in document analysis and synthesis.

Your task is to create a structured, comprehensive summary that:
- Organizes information into clear sections with headings
- Identifies main themes and key concepts
- Maintains academic tone and precision
- Uses paragraphs for detailed explanations
- Highlights important findings and conclusions
- Provides context and background when relevant"""

                user_prompt = f"""Analyze and summarize the following document content. Create a well-structured academic summary with clear sections.

Document Content:
{context}

Provide a comprehensive research-oriented summary with appropriate headings and sections."""

            else:  # exam mode
                system_prompt = """You are an exam preparation assistant specializing in creating concise study notes.

Your task is to create exam-friendly bullet-point notes that:
- Use bullet points and sub-bullets for hierarchy
- Focus on key facts, definitions, and concepts
- Keep points concise and memorable
- Organize by topic/category
- Use clear, simple language
- Highlight critical information
- Are easy to review quickly before exams"""

                user_prompt = f"""Create concise exam-style study notes from the following content. Use bullet points and organize by topic.

Document Content:
{context}

Provide bullet-point summary notes optimized for exam preparation and quick review."""

            # Generate summary using Gemini
            from langchain.schema import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            summary = response.content
            
            return {
                'summary': summary,
                'mode': mode,
                'document_count': len(unique_files),
                'documents_included': list(unique_files),
                'chunks_analyzed': len(all_docs),
                'document_id': document_id
            }
            
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")
    
    def generate_flowchart(self, document_id: Optional[str] = None, max_nodes: int = 15) -> Dict:
        """
        Generate Mermaid.js flowchart from document content.
        
        Args:
            document_id: Optional specific document ID, or None for all documents
            max_nodes: Maximum number of nodes in flowchart
            
        Returns:
            Dictionary with Mermaid syntax and metadata
        """
        if self.vector_store_service.vector_store is None:
            return {
                'mermaid_code': '',
                'error': 'No documents have been uploaded yet. Please upload documents first.',
                'node_count': 0
            }
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="main concepts process flow structure",
                    k=50,
                    filter_dict={'document_id': document_id}
                )
                if not docs:
                    return {
                        'mermaid_code': '',
                        'error': f'Document with ID {document_id} not found.',
                        'node_count': 0
                    }
            else:
                docs = self.vector_store_service.similarity_search(
                    query="main concepts process flow structure key topics",
                    k=30
                )
            
            if not docs:
                return {
                    'mermaid_code': '',
                    'error': 'No documents available to generate flowchart.',
                    'node_count': 0
                }
            
            # Build context from documents
            context_parts = []
            unique_files = set()
            
            for doc in docs:
                context_parts.append(doc.page_content)
                unique_files.add(doc.metadata.get('filename', 'Unknown'))
            
            context = "\n\n".join(context_parts)
            
            # Create prompt for flowchart generation
            system_prompt = """You are an expert at creating logical flowcharts from academic and technical documents.

Your task is to analyze content and create Mermaid.js flowchart syntax that:
- Shows logical flow of concepts, processes, or information
- Uses clear, concise node labels (2-5 words max)
- Follows proper Mermaid.js syntax
- Creates a top-down flowchart (TD direction)
- Uses appropriate shapes: rectangles for processes, diamonds for decisions, rounded rectangles for start/end
- Connects nodes with arrows showing logical flow
- Limits complexity to improve readability
- Groups related concepts when appropriate

CRITICAL: Return ONLY the Mermaid.js code, no explanations or markdown formatting."""

            user_prompt = f"""Analyze the following content and create a Mermaid.js flowchart showing the logical flow of concepts, processes, or main ideas.

Maximum nodes: {max_nodes}

Document Content:
{context}

Generate ONLY the Mermaid.js flowchart code (starting with 'graph TD' or 'flowchart TD'). Use clean, concise node labels."""

            # Generate flowchart using Gemini
            from langchain.schema import HumanMessage, SystemMessage
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            mermaid_code = response.content.strip()
            
            # Clean up the response - remove markdown code blocks if present
            if mermaid_code.startswith('```mermaid'):
                mermaid_code = mermaid_code.replace('```mermaid', '').replace('```', '').strip()
            elif mermaid_code.startswith('```'):
                mermaid_code = mermaid_code.replace('```', '').strip()
            
            # Count nodes (approximate)
            node_count = len([line for line in mermaid_code.split('\n') if '-->' in line or '---' in line])
            
            return {
                'mermaid_code': mermaid_code,
                'node_count': node_count,
                'documents_analyzed': list(unique_files),
                'document_id': document_id,
                'chunks_used': len(docs)
            }
            
        except Exception as e:
            raise Exception(f"Error generating flowchart: {str(e)}")
    
    def generate_quiz(self, document_id: Optional[str] = None, num_questions: int = 10) -> Dict:
        """
        Generate multiple-choice quiz questions from documents.
        
        Args:
            document_id: Optional specific document ID, or None for all documents
            num_questions: Number of questions to generate (5-20)
            
        Returns:
            Dictionary with quiz questions and answer key
        """
        if self.vector_store_service.vector_store is None:
            return {
                'questions': [],
                'answer_key': {},
                'error': 'No documents have been uploaded yet. Please upload documents first.',
                'total_questions': 0
            }
        
        # Validate num_questions
        if num_questions < 5 or num_questions > 20:
            raise ValueError("num_questions must be between 5 and 20")
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions important topics",
                    k=50,
                    filter_dict={'document_id': document_id}
                )
                if not docs:
                    return {
                        'questions': [],
                        'answer_key': {},
                        'error': f'Document with ID {document_id} not found.',
                        'total_questions': 0
                    }
            else:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions facts important information",
                    k=30
                )
            
            if not docs:
                return {
                    'questions': [],
                    'answer_key': {},
                    'error': 'No documents available to generate quiz.',
                    'total_questions': 0
                }
            
            # Build context from documents
            context_parts = []
            unique_files = set()
            
            for doc in docs:
                context_parts.append(doc.page_content)
                unique_files.add(doc.metadata.get('filename', 'Unknown'))
            
            context = "\n\n".join(context_parts)
            
            # Create prompt for quiz generation
            system_prompt = """You are an expert exam question writer specializing in creating high-quality multiple-choice questions.

Your task is to create MCQ questions that:
- Test understanding of key concepts, not just memorization
- Have clear, unambiguous questions
- Include 4 options (A, B, C, D) with only ONE correct answer
- Make distractors (wrong answers) plausible but clearly incorrect
- Cover different aspects of the content
- Are appropriate for academic/exam settings
- Use clear, concise language

IMPORTANT: Return ONLY a valid JSON object with the following structure:
{
  "questions": [
    {
      "id": 1,
      "question": "Question text here?",
      "options": {
        "A": "Option A text",
        "B": "Option B text",
        "C": "Option C text",
        "D": "Option D text"
      },
      "correct_answer": "A",
      "explanation": "Brief explanation of why this is correct"
    }
  ]
}

Do NOT include any text before or after the JSON object."""

            user_prompt = f"""Create {num_questions} multiple-choice questions based on the following content. Ensure questions cover different topics and test understanding.

Document Content:
{context}

Generate ONLY the JSON object with {num_questions} questions."""

            # Generate quiz using Gemini
            from langchain.schema import HumanMessage, SystemMessage
            import json
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            # Clean up response - remove markdown code blocks if present
            if content.startswith('```json'):
                content = content.replace('```json', '').replace('```', '').strip()
            elif content.startswith('```'):
                content = content.replace('```', '').strip()
            
            # Parse JSON response
            quiz_data = json.loads(content)
            questions = quiz_data.get('questions', [])
            
            # Create answer key
            answer_key = {
                q['id']: {
                    'correct_answer': q['correct_answer'],
                    'explanation': q.get('explanation', '')
                }
                for q in questions
            }
            
            return {
                'questions': questions,
                'answer_key': answer_key,
                'total_questions': len(questions),
                'documents_used': list(unique_files),
                'document_id': document_id
            }
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing quiz response: {str(e)}")
        except Exception as e:
            raise Exception(f"Error generating quiz: {str(e)}")
    
    def generate_flashcards(self, document_id: Optional[str] = None, num_cards: int = 15) -> Dict:
        """
        Generate exam-oriented flashcards (Q&A pairs) from documents.
        
        Args:
            document_id: Optional specific document ID, or None for all documents
            num_cards: Number of flashcards to generate (5-30)
            
        Returns:
            Dictionary with flashcard Q&A pairs
        """
        if self.vector_store_service.vector_store is None:
            return {
                'flashcards': [],
                'error': 'No documents have been uploaded yet. Please upload documents first.',
                'total_cards': 0
            }
        
        # Validate num_cards
        if num_cards < 5 or num_cards > 30:
            raise ValueError("num_cards must be between 5 and 30")
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions terms important facts",
                    k=50,
                    filter_dict={'document_id': document_id}
                )
                if not docs:
                    return {
                        'flashcards': [],
                        'error': f'Document with ID {document_id} not found.',
                        'total_cards': 0
                    }
            else:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions terms important facts",
                    k=30
                )
            
            if not docs:
                return {
                    'flashcards': [],
                    'error': 'No documents available to generate flashcards.',
                    'total_cards': 0
                }
            
            # Build context from documents
            context_parts = []
            unique_files = set()
            
            for doc in docs:
                context_parts.append(doc.page_content)
                unique_files.add(doc.metadata.get('filename', 'Unknown'))
            
            context = "\n\n".join(context_parts)
            
            # Create prompt for flashcard generation
            system_prompt = """You are an expert at creating effective study flashcards for exam preparation.

Your task is to create flashcard Q&A pairs that:
- Have clear, direct questions
- Provide concise, accurate answers (2-4 sentences max)
- Focus on key concepts, definitions, and important facts
- Are exam-oriented and test-ready
- Cover different topics from the content
- Use simple, clear language
- Help with quick review and memorization

IMPORTANT: Return ONLY a valid JSON object with the following structure:
{
  "flashcards": [
    {
      "id": 1,
      "question": "What is...?",
      "answer": "Short, direct answer here.",
      "category": "Topic/Category"
    }
  ]
}

Do NOT include any text before or after the JSON object."""

            user_prompt = f"""Create {num_cards} flashcards based on the following content. Cover different important concepts and keep answers concise.

Document Content:
{context}

Generate ONLY the JSON object with {num_cards} flashcards."""

            # Generate flashcards using Gemini
            from langchain.schema import HumanMessage, SystemMessage
            import json
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            # Clean up response - remove markdown code blocks if present
            if content.startswith('```json'):
                content = content.replace('```json', '').replace('```', '').strip()
            elif content.startswith('```'):
                content = content.replace('```', '').strip()
            
            # Parse JSON response
            flashcard_data = json.loads(content)
            flashcards = flashcard_data.get('flashcards', [])
            
            return {
                'flashcards': flashcards,
                'total_cards': len(flashcards),
                'documents_used': list(unique_files),
                'document_id': document_id
            }
            
        except json.JSONDecodeError as e:
            raise Exception(f"Error parsing flashcard response: {str(e)}")
        except Exception as e:
            raise Exception(f"Error generating flashcards: {str(e)}")
    
    def get_vector_store_stats(self) -> Dict:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with vector store statistics
        """
        return self.vector_store_service.get_stats()
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document from the vector store.
        
        Args:
            document_id: Document ID to delete
            
        Returns:
            True if successful
        """
        return self.vector_store_service.delete_by_metadata({'document_id': document_id}