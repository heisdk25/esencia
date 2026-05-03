'use client'

import { useState, useEffect, useRef } from 'react'
import Button from '@/components/Button'
import Input from '@/components/Input'
import Textarea from '@/components/Textarea'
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

export default function ResearchPage() {
  const [files, setFiles] = useState<FileList | null>(null)
  const [uploading, setUploading] = useState(false)
  const [uploadedDocs, setUploadedDocs] = useState<string[]>([])
  
  const [question, setQuestion] = useState('')
  const [chatHistory, setChatHistory] = useState<Array<{ q: string; a: string; originalA?: string }>>([])
  const [asking, setAsking] = useState(false)
  
  const [summary, setSummary] = useState('')
  const [originalSummary, setOriginalSummary] = useState('')
  const [loadingSummary, setLoadingSummary] = useState(false)
  
  const [flowchart, setFlowchart] = useState('')
  const [loadingFlowchart, setLoadingFlowchart] = useState(false)
  
  const [selectedLanguage, setSelectedLanguage] = useState('en')
  const [translating, setTranslating] = useState<{ [key: string]: boolean }>({})
  
  const chatEndRef = useRef<HTMLDivElement>(null)

  // Auto-scroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'auto' })
  }, [chatHistory])

  const handleUpload = async () => {
    if (!files || files.length === 0) return
    
    setUploading(true)
    try {
      const result = await api.uploadDocuments(files)
      if (result.error) {
        throw new Error(result.error)
      }
      setUploadedDocs((result.data as any).uploaded_files)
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

  const handleAsk = async () => {
    if (!question.trim() || uploadedDocs.length === 0) return
    
    setAsking(true)
    const currentQuestion = question
    setQuestion('')
    
    try {
      const result = await api.ask(currentQuestion, 'research')
      if (result.error) {
        throw new Error(result.error)
      }
      setChatHistory(prev => [...prev, { q: currentQuestion, a: (result.data as any).answer, originalA: (result.data as any).answer }])
    } catch (error: any) {
      console.error('Ask error:', error)
      setChatHistory(prev => [...prev, { 
        q: currentQuestion, 
        a: error.message || 'Error: Failed to get answer',
        originalA: error.message || 'Error: Failed to get answer'
      }])
    } finally {
      setAsking(false)
    }
  }

  const handleTranslateAnswer = async (index: number) => {
    if (selectedLanguage === 'en') {
      // Reset to original
      setChatHistory(prev => prev.map((item, i) => 
        i === index ? { ...item, a: item.originalA || item.a } : item
      ))
      return
    }

    setTranslating(prev => ({ ...prev, [`answer-${index}`]: true }))
    try {
      const originalText = chatHistory[index].originalA || chatHistory[index].a
      const result = await api.translate(originalText, selectedLanguage)
      if (result.error) {
        throw new Error(result.error)
      }
      setChatHistory(prev => prev.map((item, i) => 
        i === index ? { ...item, a: (result.data as any).translated_text } : item
      ))
    } catch (error: any) {
      console.error('Translation error:', error)
      alert(error.message || 'Failed to translate answer')
    } finally {
      setTranslating(prev => ({ ...prev, [`answer-${index}`]: false }))
    }
  }

  const handleSummary = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingSummary(true)
    try {
      const result = await api.getSummary('research')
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

    setTranslating(prev => ({ ...prev, summary: true }))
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
      setTranslating(prev => ({ ...prev, summary: false }))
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
      alert(error.message || 'Failed to upload documents')
    } finally {
      setUploading(false)
    }
  }

  const handleAsk = async () => {
    if (!question.trim() || uploadedDocs.length === 0) return
    
    setAsking(true)
    const currentQuestion = question
    setQuestion('')
    
    try {
      const result = await api.ask(currentQuestion, 'research')
      if (result.error) {
        throw new Error(result.error)
      }
      setChatHistory(prev => [...prev, { q: currentQuestion, a: result.data.answer, originalA: result.data.answer }])
    } catch (error: any) {
      console.error('Ask error:', error)
      setChatHistory(prev => [...prev, { 
        q: currentQuestion, 
        a: error.message || 'Error: Failed to get answer',
        originalA: error.message || 'Error: Failed to get answer'
      }])
    } finally {
      setAsking(false)
    }
  }

  const handleTranslateAnswer = async (index: number) => {
    if (selectedLanguage === 'en') {
      // Reset to original
      setChatHistory(prev => prev.map((item, i) => 
        i === index ? { ...item, a: item.originalA || item.a } : item
      ))
      return
    }

    setTranslating(prev => ({ ...prev, [`answer-${index}`]: true }))
    try {
      const originalText = chatHistory[index].originalA || chatHistory[index].a
      const result = await api.translate(originalText, selectedLanguage)
      if (result.error) {
        throw new Error(result.error)
      }
      setChatHistory(prev => prev.map((item, i) => 
        i === index ? { ...item, a: result.data.translated_text } : item
      ))
    } catch (error: any) {
      console.error('Translation error:', error)
      alert(error.message || 'Failed to translate answer')
    } finally {
      setTranslating(prev => ({ ...prev, [`answer-${index}`]: false }))
    }
  }

  const handleSummary = async () => {
    if (uploadedDocs.length === 0) return
    
    setLoadingSummary(true)
    try {
      const result = await api.getSummary('research')
      if (result.error) {
        throw new Error(result.error)
      }
      setSummary(result.data.summary)
      setOriginalSummary(result.data.summary)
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

    setTranslating(prev => ({ ...prev, summary: true }))
    try {
      const result = await api.translate(originalSummary, selectedLanguage)
      if (result.error) {
        throw new Error(result.error)
      }
      setSummary(result.data.translated_text)
    } catch (error: any) {
      console.error('Translation error:', error)
      alert(error.message || 'Failed to translate summary')
    } finally {
      setTranslating(prev => ({ ...prev, summary: false }))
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
      setFlowchart(result.data.flowchart)
    } catch (error: any) {
      console.error('Flowchart error:', error)
      setFlowchart(`graph TD\n  A[${error.message || 'Error: Failed to generate flowchart'}]`)
    } finally {
      setLoadingFlowchart(false)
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
              <h1 className="text-4xl font-bold">Research Paper Analysis</h1>
              <p className="text-gray-400 mt-2">Upload documents and analyze with AI</p>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-sm text-gray-400">Language:</span>
              <Select
                value={selectedLanguage}
                onChange={(e) => setSelectedLanguage(e.target.value)}
                className="w-40"
              >
                {LANGUAGES.map(lang => (
                  <option key={lang.value} value={lang.value}>
                    {lang.label}
                  </option>
                ))}
              </Select>
            </div>
          </div>
        </header>

        {/* Upload Section */}
        <section className="mb-8">
          <Card>
            <h2 className="text-xl font-bold mb-4">Upload Documents</h2>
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
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Q&A Section */}
            <section>
              <Card>
                <h2 className="text-xl font-bold mb-4">Ask Questions</h2>
                
                <div className="border border-white h-96 overflow-y-auto mb-4 p-4">
                  {chatHistory.length === 0 ? (
                    <p className="text-gray-400 text-sm">Ask a question to start the conversation</p>
                  ) : (
                    <div className="space-y-4">
                      {chatHistory.map((item, i) => (
                        <div key={i}>
                          <div className="mb-2">
                            <span className="text-sm font-bold">Q:</span>
                            <p className="text-sm mt-1">{item.q}</p>
                          </div>
                          <div className="border-l-2 border-white pl-4">
                            <div className="flex justify-between items-start mb-1">
                              <span className="text-sm font-bold">A:</span>
                              {selectedLanguage !== 'en' && (
                                <Button
                                  onClick={() => handleTranslateAnswer(i)}
                                  disabled={translating[`answer-${i}`]}
                                  variant="secondary"
                                  className="text-xs py-1 px-2"
                                >
                                  {translating[`answer-${i}`] ? 'Translating...' : 'Translate'}
                                </Button>
                              )}
                            </div>
                            <p className="text-sm mt-1 text-gray-300 whitespace-pre-wrap">{item.a}</p>
                          </div>
                        </div>
                      ))}
                      <div ref={chatEndRef} />
                    </div>
                  )}
                </div>
                
                <div className="flex gap-2">
                  <Input
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleAsk()}
                    placeholder="Type your question..."
                    className="flex-1"
                  />
                  <Button
                    onClick={handleAsk}
                    disabled={!question.trim() || asking}
                    variant="primary"
                  >
                    {asking ? '...' : 'Ask'}
                  </Button>
                </div>
              </Card>
            </section>

            {/* Summary Section */}
            <section>
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Summary</h2>
                  <div className="flex gap-2">
                    {summary && selectedLanguage !== 'en' && (
                      <Button
                        onClick={handleTranslateSummary}
                        disabled={translating.summary}
                        variant="secondary"
                        className="text-sm"
                      >
                        {translating.summary ? 'Translating...' : 'Translate'}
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
                
                <div className="border border-white h-96 overflow-y-auto p-4">
                  {summary ? (
                    <p className="text-sm text-gray-300 whitespace-pre-wrap leading-relaxed">
                      {summary}
                    </p>
                  ) : (
                    <p className="text-gray-400 text-sm">Click Generate to create a summary</p>
                  )}
                </div>
              </Card>
            </section>

            {/* Flowchart Section */}
            <section className="lg:col-span-2">
              <Card>
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold">Concept Flowchart</h2>
                  <Button
                    onClick={handleFlowchart}
                    disabled={loadingFlowchart}
                    variant="secondary"
                    className="text-sm"
                  >
                    {loadingFlowchart ? 'Generating...' : 'Generate'}
                  </Button>
                </div>
                
                <div className="border border-white p-8 bg-black overflow-x-auto min-h-96">
                  {flowchart ? (
                    <MermaidDiagram chart={flowchart} id="research-flowchart" />
                  ) : (
                    <div className="flex items-center justify-center min-h-80">
                      <p className="text-gray-400 text-sm">Click Generate to create a flowchart</p>
                    </div>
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
