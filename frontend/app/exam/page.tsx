'use client'

import { useState, useEffect, useRef } from 'react'
import Button from '@/components/Button'
import Card from '@/components/Card'
import Select from '@/components/Select'
import { MermaidDiagram } from '@/components/MermaidDiagram'
import { api } from '@/lib/api'

const LANGUAGES = [
  { value: 'en', label: 'English' },
  { value: 'hi', label: 'Hindi' },
  { value: 'bn', label: 'Bengali' },
  { value: 'gu', label: 'Gujarati' },
  { value: 'kn', label: 'Kannada' },
  { value: 'ml', label: 'Malayalam' },
  { value: 'mr', label: 'Marathi' },
  { value: 'or', label: 'Odia' },
  { value: 'pa', label: 'Punjabi' },
  { value: 'ta', label: 'Tamil' },
  { value: 'te', label: 'Telugu' },
]

export default function ExamPage() {
  const [files, setFiles] = useState<FileList | null>(null)
  const [uploading, setUploading] = useState(false)
  const [uploadedDocs, setUploadedDocs] = useState<string[]>([])
  
  const [summary, setSummary] = useState('')
  const [originalSummary, setOriginalSummary] = useState('')
  const [loadingSummary, setLoadingSummary] = useState(false)
  
  const [flowchart, setFlowchart] = useState('')
  const [loadingFlowchart, setLoadingFlowchart] = useState(false)
  
  const [quiz, setQuiz] = useState<any>(null)
  const [loadingQuiz, setLoadingQuiz] = useState(false)
  const [showAnswers, setShowAnswers] = useState(false)
  
  const [flashcards, setFlashcards] = useState<Array<{ question: string; answer: string }>>([])
  const [loadingFlashcards, setLoadingFlashcards] = useState(false)
  const [currentCard, setCurrentCard] = useState(0)
  const [flipped, setFlipped] = useState(false)
  
  const [selectedLanguage, setSelectedLanguage] = useState('en')
  const [translating, setTranslating] = useState(false)

  const handleUpload = async () => {
    if (!files || files.length === 0) return
    
    setUploading(true)
    try {
      const result = await api.uploadDocuments(files)
      if (result.error) {
        throw new Error(result.error)
      }
      const uploadedFiles = (result.data as any).uploaded || []
      setUploadedDocs(uploadedFiles.map((f: any) => f.filename))
      setFiles(null)
      
      // Reset file input
      const fileInput = document.getElementById('file-input') as HTMLInputElement
      if (fileInput) fileInput.value = ''
    } catch (error: any) {
      console.error('Upload error:', error)
      alert(error.message || 'Failed to upload documents')
    } finally {
      setUploading(false)
    }
  }

  const handleSummary = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingSummary(true)
    try {
      const result = await api.getSummary('exam')
      if (result.error) {
        throw new Error(result.error)
      }
      setSummary((result.data as any).summary)
      setOriginalSummary((result.data as any).summary)
    } catch (error: any) {
      console.error('Summary error:', error)
      const errorMsg = error.message || 'Error: Failed to generate summary'
      setSummary(errorMsg)
      setOriginalSummary(errorMsg)
    } finally {
      setLoadingSummary(false)
    }
  }

  const handleTranslateSummary = async () => {
    if (selectedLanguage === 'en') {
      setSummary(originalSummary)
      return
    }

    setTranslating(true)
    try {
      const result = await api.translate(originalSummary, selectedLanguage)
      if (result.error) {
        throw new Error(result.error)
      }
      setSummary((result.data as any).translated_text)
    } catch (error: any) {
      console.error('Translation error:', error)
      alert(error.message || 'Failed to translate summary')
    } finally {
      setTranslating(false)
    }
  }

  const handleFlowchart = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingFlowchart(true)
    try {
      const result = await api.generateFlowchart()
      if (result.error) {
        throw new Error(result.error)
      }
      setFlowchart((result.data as any).flowchart)
    } catch (error: any) {
      console.error('Flowchart error:', error)
      setFlowchart(`graph TD\n  A[${error.message || 'Error: Failed to generate flowchart'}]`)
    } finally {
      setLoadingFlowchart(false)
    }
  }

  const handleQuiz = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingQuiz(true)
    setShowAnswers(false)
    try {
      const result = await api.generateQuiz(10)
      if (result.error) {
        throw new Error(result.error)
      }
      setQuiz(result.data)
    } catch (error: any) {
      console.error('Quiz error:', error)
      alert(error.message || 'Failed to generate quiz')
    } finally {
      setLoadingQuiz(false)
    }
  }

  const handleFlashcards = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingFlashcards(true)
    setCurrentCard(0)
    setFlipped(false)
    try {
      const result = await api.generateFlashcards(15)
      if (result.error) {
        throw new Error(result.error)
      }
      setFlashcards((result.data as any).flashcards)
    } catch (error: any) {
      console.error('Flashcards error:', error)
      alert(error.message || 'Failed to generate flashcards')
    } finally {
      setLoadingFlashcards(false)
    }
  }

  const nextCard = () => {
    if (currentCard < flashcards.length - 1) {
      setCurrentCard(prev => prev + 1)
      setFlipped(false)
    }
  }

  const prevCard = () => {
    if (currentCard > 0) {
      setCurrentCard(prev => prev - 1)
      setFlipped(false)
    }
  }

  return (
    <main className="min-h-screen bg-black text-white">
      <div className="max-w-7xl mx-auto px-8 py-8">
        {/* Header */}
        <header className="mb-8 pb-6 border-b border-white">
          <div className="flex justify-between items-start mb-4">
            <div>
              <a href="/" className="text-sm text-gray-400 hover:text-white mb-2 inline-block">
                ← Back to Home
              </a>
              <h1 className="text-4xl font-bold">Exam Notes Assistant</h1>
              <p className="text-gray-400 mt-2">Prepare for exams with AI-powered tools</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-400">Language:</span>
              <Select
                value={selectedLanguage}
                onChange={setSelectedLanguage}
                options={LANGUAGES}
                className="w-40"
              />
            </div>
          </div>
        </header>

        {/* Upload Section */}
        <section className="mb-8">
          <Card>
            <h2 className="text-xl font-bold mb-4">Upload Study Materials</h2>
            <div className="flex flex-col md:flex-row gap-4">
              <input
                id="file-input"
                type="file"
                multiple
                accept=".pdf,.docx,.pptx,.txt,image/*"
                onChange={(e) => setFiles(e.target.files)}
                className="flex-1 border-2 border-white bg-black text-white p-2 file:border-0 file:bg-white file:text-black file:px-4 file:py-2 file:mr-4"
              />
              <Button
                onClick={handleUpload}
                disabled={!files || uploading}
                variant="primary"
              >
                {uploading ? 'Uploading...' : 'Upload'}
              </Button>
            </div>
            {uploadedDocs.length > 0 && (
              <div className="mt-4 p-4 border border-white">
                <p className="text-sm mb-2">Uploaded ({uploadedDocs.length}):</p>
                <ul className="text-sm text-gray-400 space-y-1">
                  {uploadedDocs.map((doc, i) => (
                    <li key={i}>• {doc}</li>
                  ))}
                </ul>
              </div>
            )}
          </Card>
        </section>

        {uploadedDocs.length > 0 && (
          <div className="space-y-8">
            {/* Summary Section */}
            <section>
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Quick Summary</h2>
                  <div className="flex gap-2">
                    {summary && selectedLanguage !== 'en' && (
                      <Button
                        onClick={handleTranslateSummary}
                        disabled={translating}
                        variant="secondary"
                        className="text-sm"
                      >
                        {translating ? 'Translating...' : 'Translate'}
                      </Button>
                    )}
                    <Button
                      onClick={handleSummary}
                      disabled={loadingSummary}
                      variant="secondary"
                      className="text-sm"
                    >
                      {loadingSummary ? 'Generating...' : 'Generate'}
                    </Button>
                  </div>
                </div>
                
                <div className="border border-white p-4 min-h-48">
                  {summary ? (
                    <p className="text-sm text-gray-300 whitespace-pre-wrap leading-relaxed">
                      {summary}
                    </p>
                  ) : (
                    <p className="text-gray-400 text-sm">Click Generate to create exam-focused summary</p>
                  )}
                </div>
              </Card>
            </section>

            {/* Flowchart Section */}
            <section>
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Concept Map</h2>
                  <Button
                    onClick={handleFlowchart}
                    disabled={loadingFlowchart}
                    variant="secondary"
                    className="text-sm"
                  >
                    {loadingFlowchart ? 'Generating...' : 'Generate'}
                  </Button>
                </div>
                
                <div className="border border-white p-8 bg-black overflow-x-auto min-h-64">
                  {flowchart ? (
                    <MermaidDiagram chart={flowchart} id="exam-flowchart" />
                  ) : (
                    <div className="flex items-center justify-center min-h-48">
                      <p className="text-gray-400 text-sm">Click Generate to visualize key concepts</p>
                    </div>
                  )}
                </div>
              </Card>
            </section>

            {/* Quiz Section */}
            <section>
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Practice Quiz</h2>
                  <div className="flex gap-2">
                    {quiz && (
                      <Button
                        onClick={() => setShowAnswers(!showAnswers)}
                        variant="secondary"
                        className="text-sm"
                      >
                        {showAnswers ? 'Hide Answers' : 'Show Answers'}
                      </Button>
                    )}
                    <Button
                      onClick={handleQuiz}
                      disabled={loadingQuiz}
                      variant="secondary"
                      className="text-sm"
                    >
                      {loadingQuiz ? 'Generating...' : 'New Quiz'}
                    </Button>
                  </div>
                </div>
                
                <div className="border border-white p-4 min-h-64">
                  {quiz ? (
                    <div className="space-y-6">
                      {quiz.questions.map((q: any, i: number) => (
                        <div key={i} className="border-b border-gray-700 pb-4 last:border-b-0">
                          <p className="font-bold mb-3">
                            {i + 1}. {q.question}
                          </p>
                          <div className="space-y-2 pl-4">
                            {q.options.map((opt: string, j: number) => {
                              const optStr = String(opt)
                              const optLetter = optStr.match(/^[A-D]\)/)?.[0]?.[0] || String.fromCharCode(65 + j)
                              const isCorrect = showAnswers && optLetter === q.correct_answer
                              return (
                                <div
                                  key={j}
                                  className={`text-sm ${isCorrect ? 'text-white font-bold' : 'text-gray-400'}`}
                                >
                                  {opt}
                                  {isCorrect && ' ✓'}
                                </div>
                              )
                            })}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-gray-400 text-sm">Click New Quiz to generate practice questions</p>
                  )}
                </div>
              </Card>
            </section>

            {/* Flashcards Section */}
            <section>
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Flashcards</h2>
                  <Button
                    onClick={handleFlashcards}
                    disabled={loadingFlashcards}
                    variant="secondary"
                    className="text-sm"
                  >
                    {loadingFlashcards ? 'Generating...' : 'New Set'}
                  </Button>
                </div>
                
                <div className="border border-white p-8 min-h-80 flex items-center justify-center">
                  {flashcards.length > 0 ? (
                    <div className="w-full max-w-2xl">
                      <div className="mb-4 text-center text-sm text-gray-400">
                        Card {currentCard + 1} of {flashcards.length}
                      </div>
                      
                      <div
                        onClick={() => setFlipped(!flipped)}
                        className="border-2 border-white p-8 min-h-64 flex items-center justify-center cursor-pointer hover:bg-gray-900"
                      >
                        <div className="text-center">
                          <p className="text-xs text-gray-500 mb-4">
                            {flipped ? 'ANSWER' : 'QUESTION'}
                          </p>
                          <p className="text-lg leading-relaxed">
                            {flipped 
                              ? flashcards[currentCard].answer
                              : flashcards[currentCard].question
                            }
                          </p>
                          <p className="text-xs text-gray-500 mt-4">
                            Click to flip
                          </p>
                        </div>
                      </div>
                      
                      <div className="flex justify-between mt-4">
                        <Button
                          onClick={prevCard}
                          disabled={currentCard === 0}
                          variant="secondary"
                        >
                          ← Previous
                        </Button>
                        <Button
                          onClick={nextCard}
                          disabled={currentCard === flashcards.length - 1}
                          variant="secondary"
                        >
                          Next →
                        </Button>
                      </div>
                    </div>
                  ) : (
                    <p className="text-gray-400 text-sm">Click New Set to generate flashcards</p>
                  )}
                </div>
              </Card>
            </section>
          </div>
        )}
      </div>
    </main>
  )
}
