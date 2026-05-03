"""
Vector store service for managing embeddings and FAISS vector database.
Handles text chunking, embedding generation, and vector storage.
"""
import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.docstore.document import Document


class VectorStoreService:
    """Service for managing text embeddings and FAISS vector storage."""
    
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        vector_store_path: Optional[str] = None
    ):
        """
        Initialize vector store service with Gemini embeddings.
        
        Args:
            chunk_size: Size of text chunks for splitting
            chunk_overlap: Overlap between consecutive chunks
            vector_store_path: Path to store FAISS index (default: ./data/vectors)
        """
        self.api_key = os.getenv('GOOGLE_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        self.vector_store_path = vector_store_path or os.getenv(
            'VECTOR_STORE_PATH', 
            './data/vectors'
        )
        
        # Initialize Gemini embeddings (free tier)
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=self.api_key
        )
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        
        # Load or initialize vector store
        self.vector_store = self._load_vector_store()
    
    def _load_vector_store(self) -> Optional[FAISS]:
        """
        Load existing FAISS vector store from disk if available.
        
        Returns:
            FAISS vector store or None if not found
        """
        vector_path = Path(self.vector_store_path)
        index_file = vector_path / "index.faiss"
        
        if index_file.exists():
            try:
                print(f"Loading existing vector store from {self.vector_store_path}")
                return FAISS.load_local(
                    str(vector_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            except Exception as e:
                print(f"Warning: Error loading vector store: {e}")
                print("Creating new vector store instead")
                return None
        
        print("No existing vector store found. Will create new one on first document.")
        return None
    
    def save_vector_store(self):
        """Save vector store to disk."""
        if self.vector_store:
            Path(self.vector_store_path).mkdir(parents=True, exist_ok=True)
            self.vector_store.save_local(self.vector_store_path)
            print(f"Vector store saved to {self.vector_store_path}")
    
    def chunk_text(
        self, 
        text: str, 
        metadata: Optional[Dict] = None
    ) -> List[Document]:
        """
        Split text into chunks with metadata.
        
        Args:
            text: Text to chunk
            metadata: Metadata to attach to each chunk
            
        Returns:
            List of Document objects with text chunks and metadata
        """
        if not text or not text.strip():
            raise ValueError("Cannot chunk empty text")
        
        # Split text into chunks
        chunks = self.text_splitter.split_text(text)
        
        # Create Document objects with metadata
        documents = []
        base_metadata = metadata or {}
        
        for i, chunk in enumerate(chunks):
            doc_metadata = {
                **base_metadata,
                'chunk_index': i,
                'chunk_count': len(chunks)
            }
            documents.append(
                Document(page_content=chunk, metadata=doc_metadata)
            )
        
        return documents
    
    def add_documents(
        self, 
        text: str, 
        document_id: str,
        filename: str,
        additional_metadata: Optional[Dict] = None
    ) -> int:
        """
        Chunk text, generate embeddings, and add to vector store.
        
        Args:
            text: Text to process
            document_id: Unique document identifier
            filename: Original filename
            additional_metadata: Additional metadata to store
            
        Returns:
            Number of chunks added
        """
        # Prepare metadata
        metadata = {
            'document_id': document_id,
            'filename': filename,
            **(additional_metadata or {})
        }
        
        # Chunk text
        documents = self.chunk_text(text, metadata)
        
        # Add to vector store
        if self.vector_store is None:
            # Create new vector store with first batch
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
            print(f"Created new vector store with {len(documents)} chunks")
        else:
            # Add to existing vector store
            self.vector_store.add_documents(documents)
            print(f"Added {len(documents)} chunks to vector store")
        
        # Save to disk
        self.save_vector_store()
        
        return len(documents)
    
    def similarity_search(
        self, 
        query: str, 
        k: int = 5,
        filter_dict: Optional[Dict] = None
    ) -> List[Document]:
        """
        Search for similar documents using embedding similarity.
        
        Args:
            query: Search query
            k: Number of results to return
            filter_dict: Metadata filters (e.g., {'document_id': 'abc123'})
            
        Returns:
            List of most similar documents with metadata
        """
        if self.vector_store is None:
            raise ValueError("Vector store is empty. Add documents first.")
        
        if filter_dict:
            # FAISS doesn't support filtering directly, so we retrieve more
            # results and filter manually
            results = self.vector_store.similarity_search(query, k=k*3)
            filtered = [
                doc for doc in results
                if all(doc.metadata.get(key) == value for key, value in filter_dict.items())
            ]
            return filtered[:k]
        else:
            return self.vector_store.similarity_search(query, k=k)
    
    def similarity_search_with_scores(
        self, 
        query: str, 
        k: int = 5
    ) -> List[Tuple[Document, float]]:
        """
        Search with similarity scores.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of tuples (document, similarity_score)
        """
        if self.vector_store is None:
            raise ValueError("Vector store is empty. Add documents first.")
        
        return self.vector_store.similarity_search_with_score(query, k=k)
    
    def get_retriever(self, search_kwargs: Optional[Dict] = None):
        """
        Get a LangChain retriever for use in chains.
        
        Args:
            search_kwargs: Arguments for retrieval (e.g., {'k': 5})
            
        Returns:
            LangChain retriever object
        """
        if self.vector_store is None:
            raise ValueError("Vector store is empty. Add documents first.")
        
        kwargs = search_kwargs or {'k': 5}
        return self.vector_store.as_retriever(search_kwargs=kwargs)
    
    def delete_by_metadata(self, metadata_filter: Dict) -> bool:
        """
        Delete documents by metadata (requires recreating the index).
        
        Note: FAISS doesn't support deletion directly, so this is a workaround
        that rebuilds the index without matching documents.
        
        Args:
            metadata_filter: Metadata to filter (e.g., {'document_id': 'abc123'})
            
        Returns:
            True if successful
        """
        if self.vector_store is None:
            print("Vector store is empty. Nothing to delete.")
            return False
        
        # Get all documents
        all_docs = self.vector_store.docstore._dict.values()
        
        # Filter out documents matching the criteria
        remaining_docs = [
            doc for doc in all_docs
            if not all(doc.metadata.get(key) == value for key, value in metadata_filter.items())
        ]
        
        if len(remaining_docs) == len(all_docs):
            print("No documents matched the filter. Nothing deleted.")
            return False
        
        # Rebuild vector store with remaining documents
        if remaining_docs:
            self.vector_store = FAISS.from_documents(remaining_docs, self.embeddings)
            self.save_vector_store()
            print(f"Deleted {len(all_docs) - len(remaining_docs)} document chunks")
        else:
            self.vector_store = None
            print("All documents deleted. Vector store is now empty.")
        
        return True
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with vector store statistics
        """
        if self.vector_store is None:
            return {
                'total_chunks': 0,
                'vector_store_exists': False,
                'storage_path': self.vector_store_path
            }
        
        try:
            total_chunks = self.vector_store.index.ntotal
            unique_docs = len(set(
                doc.metadata.get('document_id', 'unknown')
                for doc in self.vector_store.docstore._dict.values()
            ))
            
            return {
                'total_chunks': total_chunks,
                'unique_documents': unique_docs,
                'vector_store_exists': True,
                'storage_path': self.vector_store_path,
                'chunk_size': self.text_splitter._chunk_size,
                'chunk_overlap': self.text_splitter._chunk_overlap
            }
        except Exception as e:
            return {
                'error': str(e),
                'vector_store_exists': True,
                'storage_path': self.vector_store_path
            }
    
    def clear_all(self):
        """Clear all vectors and delete the index files."""
        self.vector_store = None
        
        vector_path = Path(self.vector_store_path)
        if vector_path.exists():
            import shutil
            shutil.rmtree(vector_path)
            print(f"Cleared vector store at {self.vector_store_path}")
