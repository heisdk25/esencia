"""
Document processing and RAG service using Google Gemini 2.5 and FAISS.
"""
import os
import uuid
import json
from typing import Dict, List, Optional
from pathlib import Path

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import RetrievalQA
from langchain.schema import HumanMessage, SystemMessage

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
            )
            
            return {
                'document_id': document_id,
                'filename': filename,
                'chunks_added': chunks_added,
                'word_count': stats['word_count'],
                'character_count': stats['character_count'],
                'status': 'processed'
            }
        except Exception as e:
            # Clear cached text on error
            self.text_extractor.clear_cache(filepath)
            raise Exception(f"Error processing document: {str(e)}")
    
    def ask(self, question: str, mode: str = "research", top_k: int = 5) -> Dict:
        """
        Answer questions using RAG with context-aware modes.
        
        Args:
            question: User question
            mode: Answer mode - 'research' (detailed) or 'exam' (concise)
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
            document_id: Optional specific document ID to summarize
            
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
                all_docs = self.vector_store_service.similarity_search(
                    query="summary overview main topics key points",
                    k=20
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
            document_id: Optional specific document ID
            max_nodes: Maximum number of nodes in flowchart
            
        Returns:
            Dictionary with Mermaid syntax
        """
        if self.vector_store_service.vector_store is None:
            return {
                'flowchart': 'graph TD\n  A[No documents uploaded]',
                'node_count': 1
            }
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="main concepts process flow structure",
                    k=30,
                    filter_dict={'document_id': document_id}
                )
            else:
                docs = self.vector_store_service.similarity_search(
                    query="main concepts process flow structure key topics",
                    k=20
                )
            
            if not docs:
                return {
                    'flowchart': 'graph TD\n  A[No relevant content found]',
                    'node_count': 1
                }
            
            # Build context
            context_parts = []
            unique_files = set()
            
            for doc in docs:
                context_parts.append(doc.page_content)
                unique_files.add(doc.metadata.get('filename', 'Unknown'))
            
            context = "\n\n".join(context_parts)
            
            # Create prompt
            system_prompt = f"""You are an expert at creating logical flowcharts from documents.

Create a Mermaid.js flowchart that:
- Shows logical flow of concepts or processes
- Uses clear, concise node labels (2-5 words max)
- Follows proper Mermaid.js syntax
- Uses 'graph TD' for top-down direction
- Limits to about {max_nodes} nodes
- Uses --> for connections

CRITICAL: Return ONLY the Mermaid.js code, no explanations or markdown."""

            user_prompt = f"""Create a Mermaid.js flowchart from this content:

{context}

Generate ONLY the Mermaid.js code (starting with 'graph TD')."""

            # Generate flowchart
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            mermaid_code = response.content.strip()
            
            # Clean up response
            if mermaid_code.startswith('```mermaid'):
                mermaid_code = mermaid_code.replace('```mermaid', '').replace('```', '').strip()
            elif mermaid_code.startswith('```'):
                mermaid_code = mermaid_code.replace('```', '').strip()
            
            # Count nodes
            node_count = len([line for line in mermaid_code.split('\n') if '-->' in line])
            
            return {
                'flowchart': mermaid_code,
                'node_count': node_count,
                'documents_analyzed': list(unique_files)
            }
            
        except Exception as e:
            raise Exception(f"Error generating flowchart: {str(e)}")
    
    def generate_quiz(self, document_id: Optional[str] = None, num_questions: int = 10) -> Dict:
        """
        Generate multiple-choice quiz questions.
        
        Args:
            document_id: Optional specific document ID
            num_questions: Number of questions (5-20)
            
        Returns:
            Dictionary with quiz questions and answer key
        """
        if self.vector_store_service.vector_store is None:
            return {
                'questions': [],
                'answer_key': {},
                'total_questions': 0
            }
        
        if num_questions < 5 or num_questions > 20:
            raise ValueError("num_questions must be between 5 and 20")
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions important topics",
                    k=30,
                    filter_dict={'document_id': document_id}
                )
            else:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions facts important information",
                    k=20
                )
            
            if not docs:
                return {
                    'questions': [],
                    'answer_key': {},
                    'total_questions': 0
                }
            
            # Build context
            context_parts = []
            for doc in docs:
                context_parts.append(doc.page_content)
            
            context = "\n\n".join(context_parts)
            
            # Create prompt
            system_prompt = f"""Create {num_questions} multiple-choice questions from the content.

Format as JSON:
{{
  "questions": [
    {{
      "id": 1,
      "question": "Question text?",
      "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
      "correct_answer": "A"
    }}
  ]
}}

Return ONLY valid JSON, no other text."""

            user_prompt = f"""Content:
{context}

Generate {num_questions} MCQs as JSON."""

            # Generate quiz
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            # Clean up
            if content.startswith('```json'):
                content = content.replace('```json', '').replace('```', '').strip()
            elif content.startswith('```'):
                content = content.replace('```', '').strip()
            
            # Parse JSON
            quiz_data = json.loads(content)
            questions = quiz_data.get('questions', [])
            
            # Create answer key
            answer_key = {q['id']: q['correct_answer'] for q in questions}
            
            return {
                'questions': questions,
                'answer_key': answer_key,
                'total_questions': len(questions)
            }
            
        except Exception as e:
            raise Exception(f"Error generating quiz: {str(e)}")
    
    def generate_flashcards(self, document_id: Optional[str] = None, num_cards: int = 15) -> Dict:
        """
        Generate flashcards (Q&A pairs).
        
        Args:
            document_id: Optional specific document ID
            num_cards: Number of flashcards (5-30)
            
        Returns:
            Dictionary with flashcards
        """
        if self.vector_store_service.vector_store is None:
            return {
                'flashcards': [],
                'total_cards': 0
            }
        
        if num_cards < 5 or num_cards > 30:
            raise ValueError("num_cards must be between 5 and 30")
        
        try:
            # Get relevant documents
            if document_id:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions terms",
                    k=30,
                    filter_dict={'document_id': document_id}
                )
            else:
                docs = self.vector_store_service.similarity_search(
                    query="key concepts definitions terms important facts",
                    k=20
                )
            
            if not docs:
                return {
                    'flashcards': [],
                    'total_cards': 0
                }
            
            # Build context
            context_parts = []
            for doc in docs:
                context_parts.append(doc.page_content)
            
            context = "\n\n".join(context_parts)
            
            # Create prompt
            system_prompt = f"""Create {num_cards} flashcards from the content.

Format as JSON:
{{
  "flashcards": [
    {{
      "question": "Question?",
      "answer": "Short answer (2-3 sentences max)"
    }}
  ]
}}

Return ONLY valid JSON, no other text."""

            user_prompt = f"""Content:
{context}

Generate {num_cards} flashcards as JSON."""

            # Generate flashcards
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            # Clean up
            if content.startswith('```json'):
                content = content.replace('```json', '').replace('```', '').strip()
            elif content.startswith('```'):
                content = content.replace('```', '').strip()
            
            # Parse JSON
            flashcard_data = json.loads(content)
            flashcards = flashcard_data.get('flashcards', [])
            
            return {
                'flashcards': flashcards,
                'total_cards': len(flashcards)
            }
            
        except Exception as e:
            raise Exception(f"Error generating flashcards: {str(e)}")
    
    def get_vector_store_stats(self) -> Dict:
        """Get vector store statistics."""
        return self.vector_store_service.get_stats()
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document from vector store."""
        return self.vector_store_service.delete_by_metadata({'document_id': document_id})
