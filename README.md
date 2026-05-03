# Esencia - Document Intelligence System

**AI-powered document analysis for Research & Exams using 100% Free Tier Services**

A complete RAG (Retrieval-Augmented Generation) system with Flask backend and Next.js frontend, featuring:
- 📄 Multi-format document processing (PDF, DOCX, PPTX, TXT, Images)
- 🤖 AI-powered Q&A, summaries, and concept mapping
- 📝 Exam tools: Quiz generation, flashcards
- 🌍 Multilingual support (11 languages via Sarvam AI)
- 🎨 Minimal black & white interface
- 💰 **100% Free Tier** - No paid services required

## 🏗️ Architecture

### Tech Stack (All Free)
- **Backend**: Flask 3.0 + Python 3.9+
- **AI/LLM**: Google Gemini 2.5 Flash (Free tier: 15 RPM, 1M TPM, 1.5M TPD)
- **Vector DB**: FAISS (CPU-only, local storage)
- **Translation**: Sarvam AI (Free tier available)
- **Frontend**: Next.js 14 + React 18 + Tailwind CSS
- **Document Processing**: PyPDF, python-docx, python-pptx, Tesseract OCR

### Project Structure

```
esencia/
├── app/                     # Flask Backend
│   ├── routes/             
│   │   ├── documents.py     # All API endpoints
│   │   └── health.py        # Health check
│   ├── services/           
│   │   ├── document_service.py      # Core RAG logic
│   │   ├── text_extractor.py        # Multi-format extraction
│   │   ├── vector_store.py          # FAISS vector DB
│   │   └── translation_service.py   # Sarvam AI integration
│   └── utils/
│       └── file_validators.py       # File validation
├── data/
│   ├── uploads/             # Uploaded documents
│   └── vectors/             # FAISS index storage
├── frontend/                # Next.js Frontend
│   ├── app/
│   │   ├── page.tsx         # Landing page
│   │   ├── research/        # Research analysis page
│   │   └── exam/            # Exam preparation page
│   ├── components/          # Reusable UI components
│   └── lib/
│       └── api.ts           # API client
├── app.py                   # Flask entry point
├── requirements.txt         # Python dependencies
└── .env.example             # Environment template
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.9+** - [Download](https://www.python.org/downloads/)
2. **Node.js 18+** - [Download](https://nodejs.org/)
3. **Git** - [Download](https://git-scm.com/)
4. **Tesseract OCR** (optional, for image text extraction) - [Download](https://github.com/UB-Mannheim/tesseract/wiki)

### Backend Setup

1. **Clone and navigate:**
   ```bash
   cd esencia
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   ```bash
   copy .env.example .env  # Windows
   cp .env.example .env    # Linux/Mac
   ```

5. **Get API keys (All Free):**
   
   **Google Gemini API (Required):**
   - Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Create a new API key (free tier included)
   - Add to `.env`: `GOOGLE_API_KEY=your-key-here`
   
   **Sarvam AI (Optional - for translation):**
   - Visit [Sarvam AI](https://www.sarvam.ai/)
   - Sign up for free tier
   - Add to `.env`: `SARVAM_API_KEY=your-key-here`

6. **Run backend:**
   ```bash
   python app.py
   ```
   Backend runs on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure environment:**
   ```bash
   copy .env.local.example .env.local  # Windows
   cp .env.local.example .env.local    # Linux/Mac
   ```
   
   Edit `.env.local`:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:5000
   ```

4. **Run frontend:**
   ```bash
   npm run dev
   ```
   Frontend runs on `http://localhost:3000`

## 📖 Usage

### 1. Access the Application
   Open browser: `http://localhost:3000`

### 2. Research Paper Analysis
   - Click "Start Research"
   - Upload documents (PDF, DOCX, PPTX, TXT, images)
   - Ask detailed questions → Get comprehensive answers
   - Generate structured summaries
   - Create concept flowcharts (Mermaid.js)
   - Translate to 11 languages

### 3. Exam Preparation
   - Click "Prepare for Exam"
   - Upload study materials
   - Generate concise summaries
   - Create practice quizzes (5-20 MCQs)
   - Generate flashcards (5-30 cards)
   - Visualize key concepts
   - Translate content

## 🔌 API Endpoints

### Health
- `GET /health` - System health check

### Documents
- `POST /api/documents/upload` - Upload multiple documents
- `GET /api/documents/stats` - Get document statistics
- `DELETE /api/documents/delete` - Delete all documents

### RAG Features
- `POST /api/documents/ask` - Question answering (research/exam mode)
- `POST /api/documents/summarize` - Generate summaries
- `POST /api/documents/query` - Basic document query

### Exam Tools
- `POST /api/documents/quiz` - Generate MCQ quiz (5-20 questions)
- `POST /api/documents/flashcards` - Generate flashcards (5-30 cards)
- `POST /api/documents/flowchart` - Generate Mermaid flowchart

### Translation
- `POST /api/documents/translate` - Translate text
- `POST /api/documents/translate/batch` - Batch translation
- `GET /api/documents/translate/languages` - Supported languages

## 🧪 Testing

### Backend Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Validate API without documents
python validate_api.py
```

### Frontend Tests
```bash
cd frontend
npm run lint
npm run build  # Verify production build
```

## 💰 Free Tier Limits

### Google Gemini 2.5 Flash (Free)
- **Rate Limits**: 15 requests/min, 1M tokens/min, 1.5M tokens/day
- **Context**: 1M token context window
- **Cost**: $0 forever (as of 2026)

### FAISS Vector Database
- **Storage**: Local filesystem (unlimited, disk-dependent)
- **Performance**: CPU-only (fast for <10k documents)
- **Cost**: $0 forever

### Sarvam AI Translation (Free Tier)
- **Languages**: English + 10 Indic languages
- **Limits**: Check [Sarvam AI pricing](https://www.sarvam.ai/)
- **Optional**: System works without translation

## ⚙️ Configuration

### Environment Variables

**Backend (`.env`):**
```env
GOOGLE_API_KEY=your-gemini-key           # Required
SARVAM_API_KEY=your-sarvam-key          # Optional
VECTOR_STORE_PATH=./data/vectors         # Default
MAX_UPLOAD_SIZE=16777216                 # 16MB
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe  # Optional
```

**Frontend (`.env.local`):**
```env
NEXT_PUBLIC_API_URL=http://localhost:5000
```

## 🎨 Features

### Document Processing
- ✅ PDF text extraction (PyPDF)
- ✅ DOCX processing (python-docx)
- ✅ PPTX slide extraction (python-pptx)
- ✅ Plain text files
- ✅ Image OCR (Tesseract)
- ✅ Multi-file upload
- ✅ Duplicate filename handling

### AI Capabilities
- ✅ Retrieval-Augmented Generation (RAG)
- ✅ Semantic search (FAISS + embeddings)
- ✅ Text chunking (RecursiveCharacterTextSplitter)
- ✅ Research mode (detailed, academic)
- ✅ Exam mode (concise, bullet points)
- ✅ Confidence scoring
- ✅ Source attribution

### Exam Tools
- ✅ MCQ quiz generation (5-20 questions)
- ✅ Flashcard creation (5-30 cards)
- ✅ Answer key generation
- ✅ Concept mapping (Mermaid flowcharts)

### Multilingual
- ✅ 11 languages: English, Hindi, Bengali, Gujarati, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, Telugu
- ✅ Single text translation
- ✅ Batch translation (up to 50 texts)
- ✅ No page reload (client-side state)

### UI/UX
- ✅ Minimal black & white design
- ✅ No animations (performance)
- ✅ Mobile responsive
- ✅ Loading states
- ✅ Error handling
- ✅ File type validation

## 🐛 Troubleshooting

### Backend Issues

**Import errors:**
```bash
pip install --upgrade -r requirements.txt
```

**FAISS CPU version issues:**
```bash
pip uninstall faiss-cpu
pip install faiss-cpu==1.7.4
```

**Tesseract not found:**
- Install Tesseract OCR
- Update `TESSERACT_PATH` in `.env`
- Or comment out OCR code in `text_extractor.py`

### Frontend Issues

**Module not found:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

**API connection refused:**
- Ensure backend is running on port 5000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Verify CORS is enabled in Flask

**Mermaid rendering issues:**
```bash
npm install mermaid@^10.6.1
```

## 📝 License

MIT License - Feel free to use for personal and commercial projects.

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📧 Support

For issues and questions:
- Create an issue on GitHub
- Check existing issues for solutions
- Review troubleshooting section

---

**Built with ❤️ using 100% free tier services**

## Technology Stack

- **Python 3.10+** - Core language
- **Flask 3.0.0** - Web framework
- **Google Gemini 2.5** - LLM (Free tier: gemini-2.0-flash-exp)
- **FAISS** - Vector database (CPU version, completely free)
- **LangChain** - RAG orchestration
- **Document Processing**: PyPDF, python-docx, python-pptx
- **OCR**: Tesseract + Pillow (for image-based documents)

## Features

✅ **Completely Free Stack**: Uses Gemini's free tier and FAISS (no paid services)
✅ **Multi-format Support**: PDF, DOCX, PPTX, TXT, images (PNG, JPG)
✅ **OCR Capability**: Extract text from images and scanned documents
✅ **Vector Search**: FAISS for fast similarity search
✅ **RESTful API**: Clean endpoint design
✅ **CORS Enabled**: Ready for frontend integration

## Getting Your Free API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

## OCR Setup (Optional)

For image-based document processing, install Tesseract:
- **Windows**: Download from [tesseract-ocr](https://github.com/UB-Mannheim/tesseract/wiki)
- **Linux**: `sudo apt-get install tesseract-ocr`
- **Mac**: `brew install tesseract`

Update `TESSERACT_PATH` in `.env` with installation location.

## Next Steps

1. ✅ Document text extraction implemented
2. ✅ Vector database configured (FAISS)
3. ✅ LLM integration complete (Gemini 2.5)
4. Add authentication and rate limiting
5. Implement document management (list, delete)
6. Add logging and monitoring
