# Next.js Frontend for Esencia

A minimal, black & white themed frontend for the RAG document analysis system.

## Setup

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Configure API URL:**
   Create `.env.local`:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:5000
   ```

3. **Run development server:**
   ```bash
   npm run dev
   ```

4. **Open browser:**
   Navigate to [http://localhost:3000](http://localhost:3000)

## Project Structure

```
frontend/
├── app/                  # App Router pages
│   ├── layout.tsx       # Root layout
│   ├── page.tsx         # Home page
│   └── globals.css      # Global styles
├── components/          # Reusable components
│   ├── Button.tsx
│   ├── Input.tsx
│   ├── Textarea.tsx
│   ├── Select.tsx
│   └── Card.tsx
├── lib/                 # Utilities
│   └── api.ts          # API client
├── public/              # Static assets
├── tailwind.config.js   # Tailwind config
└── package.json
```

## Design System

**Colors:**
- Background: `#ffffff` (white)
- Foreground: `#000000` (black)
- Muted: `#666666` (gray)

**Typography:**
- Font: Inter, system-ui
- No custom font loading
- Minimal hierarchy

**Features:**
- No animations
- No transitions
- Sharp borders
- High contrast
- Mobile responsive

## Building for Production

```bash
npm run build
npm start
```

## API Integration

The frontend connects to the Flask backend running on port 5000. All API calls are handled through the `apiClient` in `lib/api.ts`.

### Available Methods:
- `uploadDocuments(files)`
- `ask(question, mode, topK)`
- `getSummary(mode, documentId)`
- `generateQuiz(numQuestions, documentId)`
- `generateFlashcards(numCards, documentId)`
- `generateFlowchart(maxNodes, documentId)`
- `translate(text, targetLanguage, sourceLanguage)`
- `getStats()`
