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
      setChatHistory(prev => [...prev, { 
        q: currentQuestion, 
        a: (result.data as any).answer, 
        originalA: (result.data as any).answer 
      }])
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

  return (
    <div className="min-h-screen bg-white text-black">
      {/* Header */}
      <header className="border-b-2 border-black">
        <div className="max-w-6xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <h1 className="text-3xl font-bold">Research Paper Analysis</h1>
            <a href="/" className="text-sm border-2 border-black px-4 py-2 hover:bg-black hover:text-white">
              ← Home
            </a>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-12 space-y-12">
        {/* Upload Section */}
        <Card title="1. Upload Research Papers">
          <div className="space-y-4">
            <Input
              type="file"
              onChange={(files) => setFiles(files)}
              id="file-input"
              className="w-full"
              disabled={uploading}
              accept=".pdf,.doc,.docx,.ppt,.pptx,.txt"
              multiple
            />
            <Button 
              onClick={handleUpload}
              disabled={!files || uploading}
            >
              {uploading ? 'Uploading...' : 'Upload Papers'}
            </Button>
            {uploadedDocs.length > 0 && (
              <div className="mt-4 p-4 border border-black">
                <p className="font-medium mb-2">Uploaded Documents:</p>
                <ul className="list-disc list-inside space-y-1">
                  {uploadedDocs.map((doc, idx) => (
                    <li key={idx} className="text-sm">{doc}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </Card>

        {/* Q&A Section */}
        {uploadedDocs.length > 0 && (
          <Card title="2. Ask Questions">
            <div className="space-y-4">
              <div className="flex gap-2 items-start">
                <Input
                  value={question}
                  onChange={setQuestion}
                  placeholder="Ask a question about your research papers..."
                  className="flex-1"
                  disabled={asking}
                />
                <Select
                  value={selectedLanguage}
                  onChange={setSelectedLanguage}
                  options={LANGUAGES}
                  className="w-40"
                />
                <Button 
                  onClick={handleAsk}
                  disabled={!question.trim() || asking}
                >
                  {asking ? 'Asking...' : 'Ask'}
                </Button>
              </div>
              
              {chatHistory.length > 0 && (
                <div className="mt-6 space-y-4 max-h-96 overflow-y-auto border border-black p-4">
                  {chatHistory.map((chat, idx) => (
                    <div key={idx} className="space-y-2">
                      <div className="bg-black text-white p-3">
                        <p className="font-medium">Q: {chat.q}</p>
                      </div>
                      <div className="bg-gray-100 p-3 relative">
                        <p className="whitespace-pre-wrap">{chat.a}</p>
                        {selectedLanguage !== 'en' && (
                          <Button
                            onClick={() => handleTranslateAnswer(idx)}
                            disabled={translating[`answer-${idx}`]}
                            variant="outline"
                            className="mt-2 text-xs"
                          >
                            {translating[`answer-${idx}`] ? 'Translating...' : 'Translate'}
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                  <div ref={chatEndRef} />
                </div>
              )}
            </div>
          </Card>
        )}

        {/* Summary Section */}
        {uploadedDocs.length > 0 && (
          <Card title="3. Generate Summary">
            <div className="space-y-4">
              <div className="flex gap-2">
                <Button 
                  onClick={handleSummary}
                  disabled={loadingSummary}
                >
                  {loadingSummary ? 'Generating...' : 'Generate Summary'}
                </Button>
                {summary && selectedLanguage !== 'en' && (
                  <Button
                    onClick={handleTranslateSummary}
                    disabled={translating.summary}
                    variant="outline"
                  >
                    {translating.summary ? 'Translating...' : 'Translate Summary'}
                  </Button>
                )}
              </div>
              {summary && (
                <Textarea
                  value={summary}
                  onChange={() => {}}
                  rows={10}
                  className="w-full"
                  readOnly
                />
              )}
            </div>
          </Card>
        )}

        {/* Flowchart Section */}
        {uploadedDocs.length > 0 && (
          <Card title="4. Generate Flowchart">
            <div className="space-y-4">
              <Button 
                onClick={handleFlowchart}
                disabled={loadingFlowchart}
              >
                {loadingFlowchart ? 'Generating...' : 'Generate Flowchart'}
              </Button>
              {flowchart && (
                <div className="border-2 border-black p-4 bg-white">
                  <MermaidDiagram chart={flowchart} />
                </div>
              )}
            </div>
          </Card>
        )}
      </main>
    </div>
  )
}
