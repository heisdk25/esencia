export default function Home() {
  return (
    <main className="min-h-screen bg-black text-white">
      <div className="max-w-5xl mx-auto px-8 py-16 md:py-24">
        {/* Hero Section */}
        <section className="text-center mb-24">
          <h1 className="text-5xl md:text-7xl font-bold mb-6">
            Document Intelligence
          </h1>
          <p className="text-2xl md:text-3xl mb-4">
            for Research & Exams
          </p>
          <p className="text-lg text-gray-400 max-w-2xl mx-auto">
            AI-powered analysis system using RAG technology
          </p>
        </section>

        {/* Two Cards */}
        <section className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-16">
          {/* Card 1: Research Paper Analysis */}
          <div className="border-2 border-white p-8">
            <h2 className="text-2xl font-bold mb-4">
              Research Paper Analysis
            </h2>
            <p className="text-gray-300 mb-6 leading-relaxed">
              Deep analysis of academic papers with comprehensive summaries, 
              detailed Q&A, and concept mapping.
            </p>
            <ul className="space-y-2 mb-8 text-sm text-gray-400">
              <li>• Detailed summaries</li>
              <li>• Research-mode answers</li>
              <li>• Flowchart generation</li>
              <li>• Multi-document analysis</li>
            </ul>
            <a
              href="/research"
              className="inline-block w-full text-center py-3 border-2 border-white hover:bg-white hover:text-black"
            >
              Start Research
            </a>
          </div>

          {/* Card 2: Exam Notes Assistant */}
          <div className="border-2 border-white p-8">
            <h2 className="text-2xl font-bold mb-4">
              Exam Notes Assistant
            </h2>
            <p className="text-gray-300 mb-6 leading-relaxed">
              Convert study materials into exam-ready notes, quizzes, and 
              flashcards for efficient preparation.
            </p>
            <ul className="space-y-2 mb-8 text-sm text-gray-400">
              <li>• Concise summaries</li>
              <li>• MCQ generation</li>
              <li>• Flashcards</li>
              <li>• Quick review mode</li>
            </ul>
            <a
              href="/exam"
              className="inline-block w-full text-center py-3 border-2 border-white hover:bg-white hover:text-black"
            >
              Prepare for Exam
            </a>
          </div>
        </section>

        {/* Footer */}
        <footer className="text-center pt-8 border-t border-white text-sm text-gray-500">
          <p>Powered by Google Gemini 2.5 & FAISS</p>
        </footer>
      </div>
    </main>
  )
}
