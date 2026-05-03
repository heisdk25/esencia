import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Esencia - RAG Document Analysis',
  description: 'AI-powered document analysis and question answering system',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-black text-white">
        {children}
      </body>
    </html>
  )
}
