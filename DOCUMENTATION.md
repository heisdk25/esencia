# Esencia - Complete Technical Documentation

> **AI-Powered Document Intelligence System for Research & Exam Preparation**

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Technology Stack](#technology-stack)
3. [Architecture](#architecture)
4. [Features & Capabilities](#features--capabilities)
5. [API Reference](#api-reference)
6. [Prerequisites & Requirements](#prerequisites--requirements)
7. [Installation Guide](#installation-guide)
8. [Limitations](#limitations)
9. [Future Enhancements](#future-enhancements)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

**Esencia** is a full-stack RAG (Retrieval-Augmented Generation) document intelligence system that enables users to:
- Upload documents in multiple formats
- Ask AI-powered questions about document content
- Generate summaries, quizzes, flashcards, and concept maps
- Translate content into 11 Indian languages

The system is built with a **100% Free Tier** approach, using only free API tiers and open-source tools.

---

## 🛠️ Technology Stack

### Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **Python** | 3.9+ | Core programming language |
| **Flask** | 3.0.0 | Web framework for REST API |
| **Flask-CORS** | 4.0.0 | Cross-Origin Resource Sharing |
| **LangChain** | 0.1.20 | LLM orchestration framework |
| **LangChain-Google-GenAI** | 1.0.1 | Google Gemini integration |
| **FAISS-CPU** | 1.7.4 | Vector database for similarity search |
| **PyPDF** | 3.17.4 | PDF text extraction |
| **python-docx** | 1.1.0 | DOCX file processing |
| **python-pptx** | 0.6.23 | PowerPoint processing |
| **Pillow** | 10.2.0 | Image processing |
| **pytesseract** | 0.3.10 | OCR for image text extraction |
| **Gunicorn** | 21.2.0 | Production WSGI server |
| **python-dotenv** | 1.0.0 | Environment variable management |
| **tiktoken** | 0.5.2 | Token counting for LLMs |
| **pydantic** | 2.5.3 | Data validation |
| **numpy** | 1.24.3 | Numerical operations |
| **requests** | 2.31.0 | HTTP client for API calls |

### Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| **Next.js** | 14.0.4 | React framework with App Router |
| **React** | 18.2.0 | UI component library |
| **TypeScript** | 5.x | Type-safe JavaScript |
| **Tailwind CSS** | 3.3.0 | Utility-first CSS framework |
| **Mermaid.js** | 10.9.5 | Diagram/flowchart rendering |
| **PostCSS** | 8.x | CSS processing |
| **Autoprefixer** | 10.x | CSS vendor prefixing |
| **ESLint** | 8.x | Code linting |

### AI & ML Services

| Service | Model/Version | Purpose | Free Tier Limits |
|---------|---------------|---------|------------------|
| **Google Gemini** | gemini-2.0-flash-exp | LLM for Q&A, summaries, content generation | 15 RPM, 1M TPM, 1.5M TPD |
| **Google Embeddings** | embedding-001 | Text embeddings for vector search | Included with Gemini |
| **Sarvam AI** | Translation API | Indian language translation | Free tier available |
| **Tesseract OCR** | 5.x | Optical Character Recognition | Unlimited (local) |

---

## 🏗️ Architecture

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                │
│                    (Next.js 14 + React 18)                     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │  Home Page  │  │  Research   │  │     Exam Prep Page      │ │
│  │   page.tsx  │  │  page.tsx   │  │       page.tsx          │ │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘ │
│                           │                                     │
│                    ┌──────┴──────┐                             │
│                    │  API Client │                             │
│                    │   api.ts    │                             │
│                    └──────┬──────┘                             │
└───────────────────────────┼─────────────────────────────────────┘
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                         BACKEND                                 │
│                      (Flask 3.0)                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    ROUTES                                 │  │
│  │  ┌─────────────────────┐  ┌─────────────────────────────┐│  │
│  │  │   documents.py      │  │      health.py              ││  │
│  │  │ • /upload           │  │  • /health                  ││  │
│  │  │ • /ask              │  └─────────────────────────────┘│  │
│  │  │ • /summarize        │                                 │  │
│  │  │ • /quiz             │                                 │  │
│  │  │ • /flashcards       │                                 │  │
│  │  │ • /flowchart        │                                 │  │
│  │  │ • /translate        │                                 │  │
│  │  └─────────────────────┘                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
│                            │                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    SERVICES                               │  │
│  │  ┌──────────────────┐  ┌───────────────────────────────┐ │  │
│  │  │ document_service │  │     translation_service       │ │  │
│  │  │ (Core RAG Logic) │  │     (Sarvam AI API)          │ │  │
│  │  └────────┬─────────┘  └───────────────────────────────┘ │  │
│  │           │                                               │  │
│  │  ┌────────┴─────────┐  ┌───────────────────────────────┐ │  │
│  │  │  text_extractor  │  │        vector_store           │ │  │
│  │  │ (PDF/DOCX/PPTX)  │  │    (FAISS + Embeddings)       │ │  │
│  │  └──────────────────┘  └───────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌─────────────────────┐     ┌─────────────────────────────┐
│    LOCAL STORAGE    │     │      EXTERNAL APIS          │
│  ┌───────────────┐  │     │  ┌─────────────────────┐   │
│  │ data/uploads/ │  │     │  │  Google Gemini AI   │   │
│  │ data/vectors/ │  │     │  │  (LLM + Embeddings) │   │
│  └───────────────┘  │     │  └─────────────────────┘   │
└─────────────────────┘     │  ┌─────────────────────┐   │
                            │  │    Sarvam AI        │   │
                            │  │   (Translation)     │   │
                            │  └─────────────────────┘   │
                            └─────────────────────────────┘
```

### Data Flow

```
Document Upload → Text Extraction → Chunking → Embedding → FAISS Storage
                                                              ↓
User Query → Query Embedding → Similarity Search → Context Retrieval
                                                              ↓
                                    LLM (Gemini) + Context → Response
```

---

## ✨ Features & Capabilities

### 1. Document Processing

| Feature | Description | Supported Formats |
|---------|-------------|-------------------|
| **Multi-format Upload** | Upload and process various document types | PDF, DOCX, PPTX, TXT, PNG, JPG, JPEG |
| **Text Extraction** | Automatic text extraction with format preservation | All supported formats |
| **OCR Support** | Extract text from images using Tesseract | PNG, JPG, JPEG |
| **Batch Upload** | Upload multiple documents simultaneously | All formats |
| **Duplicate Handling** | Automatic renaming of duplicate files | - |

### 2. Research Mode Features

| Feature | Description |
|---------|-------------|
| **Detailed Q&A** | Ask questions and receive comprehensive, research-oriented answers |
| **Structured Summaries** | Generate academic-style summaries with sections and headings |
| **Concept Flowcharts** | Create visual flowcharts showing relationships between concepts |
| **Multi-document Analysis** | Analyze and cross-reference multiple documents |
| **Source Citations** | Answers include references to source documents |
| **Confidence Scoring** | AI provides confidence levels for answers |

### 3. Exam Prep Mode Features

| Feature | Description | Customization |
|---------|-------------|---------------|
| **Bullet-point Summaries** | Concise, exam-friendly study notes | - |
| **Quiz Generation** | Multiple-choice questions with answer keys | 5-20 questions |
| **Flashcard Creation** | Q&A pairs for quick review | 5-30 cards |
| **Visual Flowcharts** | Simplified concept maps | 5-30 nodes |

### 4. Translation Features

| Feature | Description |
|---------|-------------|
| **11 Languages** | Hindi, Bengali, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati, Odia, Punjabi, English |
| **Single Text Translation** | Translate individual responses |
| **Batch Translation** | Translate multiple texts at once |
| **Academic Tone Preservation** | Maintains formal/academic language style |

### 5. Vector Store Operations

| Feature | Description |
|---------|-------------|
| **Persistent Storage** | FAISS index saved to disk |
| **Semantic Search** | Find relevant content based on meaning |
| **Document Deletion** | Remove documents from vector store |
| **Statistics** | View document count, chunk count, etc. |

---

## 📡 API Reference

### Base URL
```
http://localhost:5000
```

### Endpoints

#### Health Check
```http
GET /api/health
```
Returns server health status.

---

#### Upload Documents
```http
POST /api/documents/upload
Content-Type: multipart/form-data

files: [file1, file2, ...]
```

**Response:**
```json
{
  "message": "Processed 2 of 2 files",
  "uploaded": [
    {"filename": "doc1.pdf", "document_id": "uuid", "status": "success"}
  ],
  "failed": [],
  "summary": {"total": 2, "successful": 2, "failed": 0}
}
```

---

#### Ask Question
```http
POST /api/documents/ask
Content-Type: application/json

{
  "question": "What is machine learning?",
  "mode": "research",  // or "exam"
  "top_k": 5
}
```

**Response:**
```json
{
  "answer": "Detailed answer...",
  "sources": [...],
  "mode": "research",
  "confidence": "high",
  "context_chunks_used": 5
}
```

---

#### Generate Summary
```http
POST /api/documents/summarize
Content-Type: application/json

{
  "mode": "research",  // or "exam"
  "document_id": "optional-uuid"
}
```

---

#### Generate Flowchart
```http
POST /api/documents/flowchart
Content-Type: application/json

{
  "document_id": "optional-uuid",
  "max_nodes": 15
}
```

**Response:**
```json
{
  "flowchart": "graph TD\n  A[Concept] --> B[Related]",
  "node_count": 10,
  "documents_analyzed": ["doc1.pdf"]
}
```

---

#### Generate Quiz
```http
POST /api/documents/quiz
Content-Type: application/json

{
  "document_id": "optional-uuid",
  "num_questions": 10
}
```

**Response:**
```json
{
  "questions": [
    {
      "id": 1,
      "question": "What is...?",
      "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
      "correct_answer": "A"
    }
  ],
  "answer_key": {"1": "A"},
  "total_questions": 10
}
```

---

#### Generate Flashcards
```http
POST /api/documents/flashcards
Content-Type: application/json

{
  "document_id": "optional-uuid",
  "num_cards": 15
}
```

---

#### Translate Text
```http
POST /api/documents/translate
Content-Type: application/json

{
  "text": "Text to translate",
  "target_language": "hindi",
  "source_language": "english",
  "preserve_academic_tone": true
}
```

---

#### Get Supported Languages
```http
GET /api/documents/translate/languages
```

---

#### Delete Document
```http
DELETE /api/documents/{document_id}
```

---

#### Get Statistics
```http
GET /api/documents/stats
```

---

## 📋 Prerequisites & Requirements

### System Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **OS** | Windows 10, macOS 10.15, Ubuntu 18.04 | Latest versions |
| **RAM** | 4 GB | 8 GB+ |
| **Storage** | 2 GB free | 5 GB+ (for large document sets) |
| **CPU** | Dual-core | Quad-core+ |

### Software Requirements

| Software | Version | Required | Installation |
|----------|---------|----------|--------------|
| **Python** | 3.9+ | ✅ Yes | [python.org](https://python.org) |
| **Node.js** | 18+ | ✅ Yes | [nodejs.org](https://nodejs.org) |
| **npm** | 9+ | ✅ Yes | Included with Node.js |
| **Git** | Any | ✅ Yes | [git-scm.com](https://git-scm.com) |
| **Tesseract OCR** | 5.x | ⚠️ Optional | [GitHub](https://github.com/UB-Mannheim/tesseract/wiki) |

### API Keys Required

| Service | Required | Purpose | How to Get |
|---------|----------|---------|------------|
| **Google Gemini API** | ✅ Yes | LLM & Embeddings | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **Sarvam AI API** | ⚠️ Optional | Translation | [Sarvam AI](https://www.sarvam.ai/) |

### Environment Variables

Create a `.env` file in the project root:

```env
# Required
GOOGLE_API_KEY=your-google-api-key-here

# Optional
SARVAM_API_KEY=your-sarvam-api-key-here
SECRET_KEY=your-secret-key-for-flask
FLASK_ENV=development
PORT=5000

# Optional - Tesseract path (Windows)
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

---

## 🚀 Installation Guide

### Backend Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd esencia

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file with API keys
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# 6. Edit .env and add your API keys

# 7. Run backend server
python app.py
```

Backend will be available at: `http://localhost:5000`

### Frontend Setup

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm install

# 3. Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:5000" > .env.local

# 4. Run development server
npm run dev
```

Frontend will be available at: `http://localhost:3000`

---

## ⚠️ Limitations

### Technical Limitations

| Limitation | Description | Workaround |
|------------|-------------|------------|
| **File Size** | Maximum 16MB per file | Split large documents |
| **OCR Accuracy** | Depends on image quality | Use high-resolution images |
| **Rate Limits** | Google Gemini: 15 requests/minute | Add delay between requests |
| **Token Limits** | Large documents may exceed context window | Documents are chunked automatically |
| **Local Storage** | FAISS runs locally, limited by RAM | Use cloud solutions for scale |

### Feature Limitations

| Limitation | Description |
|------------|-------------|
| **No Real-time Collaboration** | Single-user system, no multi-user support |
| **No Authentication** | No user login or session management |
| **No Document Versioning** | No history of document changes |
| **English-centric** | Best performance with English documents |
| **No Audio/Video** | Only text-based documents supported |
| **No Scanned PDF OCR** | PDFs must have extractable text (not image-based) |

### API Limitations

| Service | Limitation |
|---------|------------|
| **Google Gemini Free Tier** | 15 RPM, 1M tokens/minute, 1.5M tokens/day |
| **Sarvam AI** | Limited to Indian languages |
| **FAISS** | CPU-only, no GPU acceleration in free version |

---

## 🚀 Future Enhancements

### Short-term Improvements

| Enhancement | Description | Priority |
|-------------|-------------|----------|
| **User Authentication** | Add login/signup functionality | High |
| **Document History** | Track uploaded documents and sessions | High |
| **Scanned PDF Support** | OCR integration for image-based PDFs | Medium |
| **Audio Transcription** | Support for audio file uploads | Medium |
| **Progress Indicators** | Real-time upload/processing progress | Medium |
| **Dark/Light Theme Toggle** | User preference for theme | Low |

### Medium-term Improvements

| Enhancement | Description | Priority |
|-------------|-------------|----------|
| **Cloud Deployment** | Deploy to AWS/GCP/Azure | High |
| **Database Integration** | PostgreSQL/MongoDB for metadata | High |
| **Multi-user Support** | Separate document stores per user | High |
| **Export Features** | Export summaries/quizzes as PDF/Word | Medium |
| **Collaborative Features** | Share documents and notes | Medium |
| **Mobile App** | React Native or Flutter app | Low |

### Long-term Vision

| Enhancement | Description |
|-------------|-------------|
| **Custom Fine-tuning** | Train custom models on specific domains |
| **Video Analysis** | Extract and analyze video content |
| **Advanced Analytics** | Learning progress tracking and insights |
| **Integration APIs** | Connect with LMS platforms (Moodle, Canvas) |
| **Offline Mode** | Local LLM support for offline usage |
| **Multi-language OCR** | Support for non-English document OCR |
| **Voice Interface** | Voice Q&A capability |
| **Smart Scheduling** | AI-powered study schedule generation |

### Technical Debt

| Item | Description |
|------|-------------|
| **Test Coverage** | Increase unit and integration tests |
| **Error Handling** | More robust error handling and logging |
| **Caching** | Add Redis for response caching |
| **Rate Limiting** | Implement API rate limiting |
| **Documentation** | API documentation with Swagger/OpenAPI |

---

## 🔧 Troubleshooting

### Common Issues

#### Backend Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `GOOGLE_API_KEY not found` | Missing API key | Add key to `.env` file |
| `ModuleNotFoundError` | Missing dependency | Run `pip install -r requirements.txt` |
| `Port 5000 in use` | Another process using port | Change port in `app.py` or kill process |
| `FAISS import error` | Incompatible version | Reinstall with `pip install faiss-cpu==1.7.4` |

#### Frontend Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `CORS error` | Backend not running | Start backend server first |
| `Connection refused` | Wrong API URL | Check `.env.local` configuration |
| `npm install fails` | Node version | Upgrade to Node.js 18+ |
| `Build error` | TypeScript errors | Run `npm run lint` to check |

#### OCR Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `Tesseract not found` | Not installed | Install Tesseract OCR |
| `Poor OCR quality` | Low image quality | Use higher resolution images |
| `Wrong path` | Incorrect path in env | Update `TESSERACT_PATH` |

### Getting Help

1. Check the error logs in the terminal
2. Verify all environment variables are set correctly
3. Ensure all dependencies are installed
4. Check API rate limits haven't been exceeded
5. Restart both backend and frontend servers

---

## 📄 License

This project is open source. See LICENSE file for details.

---

## 👥 Contributing

Contributions are welcome! Please read the contribution guidelines before submitting PRs.

---

*Last Updated: January 2026*
