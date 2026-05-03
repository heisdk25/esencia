'use client'

import { useEffect, useRef, useState } from 'react'

interface MermaidDiagramProps {
  chart: string
  id?: string
}

export function MermaidDiagram({ chart, id = 'mermaid-diagram' }: MermaidDiagramProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    if (!chart || !containerRef.current) {
      setIsLoading(false)
      return
    }

    let isMounted = true
    setError(null)
    setIsLoading(true)

    const renderDiagram = async () => {
      try {
        // Dynamic import to avoid SSR issues
        const mermaid = (await import('mermaid')).default
        
        // Initialize with black & white theme
        mermaid.initialize({
          startOnLoad: false,
          theme: 'dark',
          themeVariables: {
            // Background and primary colors
            primaryColor: '#000000',
            primaryTextColor: '#ffffff',
            primaryBorderColor: '#ffffff',
            
            // Line colors
            lineColor: '#ffffff',
            
            // Secondary colors
            secondaryColor: '#1a1a1a',
            secondaryTextColor: '#ffffff',
            secondaryBorderColor: '#ffffff',
            
            // Tertiary colors
            tertiaryColor: '#333333',
            tertiaryTextColor: '#ffffff',
            tertiaryBorderColor: '#ffffff',
            
            // Background
            background: '#000000',
            mainBkg: '#000000',
            secondBkg: '#1a1a1a',
            tertiaryBkg: '#333333',
            
            // Text
            textColor: '#ffffff',
            fontFamily: 'Inter, system-ui, sans-serif',
            
            // Node styling
            nodeBorder: '#ffffff',
            clusterBkg: '#000000',
            clusterBorder: '#ffffff',
            
            // Edge styling
            edgeLabelBackground: '#000000',
            
            // Specific diagram types
            actorBkg: '#000000',
            actorBorder: '#ffffff',
            actorTextColor: '#ffffff',
            actorLineColor: '#ffffff',
            signalColor: '#ffffff',
            signalTextColor: '#ffffff',
            labelBoxBkgColor: '#000000',
            labelBoxBorderColor: '#ffffff',
            labelTextColor: '#ffffff',
            loopTextColor: '#ffffff',
            noteBorderColor: '#ffffff',
            noteBkgColor: '#000000',
            noteTextColor: '#ffffff',
            activationBorderColor: '#ffffff',
            activationBkgColor: '#1a1a1a',
            sequenceNumberColor: '#000000',
          },
          flowchart: {
            curve: 'basis',
            padding: 20,
          },
          sequence: {
            diagramMarginX: 20,
            diagramMarginY: 20,
            actorMargin: 50,
            boxMargin: 10,
            boxTextMargin: 5,
            noteMargin: 10,
            messageMargin: 35,
          },
        })

        // Clean up previous diagram
        if (containerRef.current) {
          containerRef.current.innerHTML = ''
        }

        // Generate unique ID for this render
        const diagramId = `${id}-${Date.now()}`
        
        // Render the diagram
        const { svg } = await mermaid.render(diagramId, chart)
        
        // Only update DOM if component is still mounted
        if (isMounted && containerRef.current) {
          containerRef.current.innerHTML = svg
          setIsLoading(false)
        }
      } catch (err) {
        console.error('Mermaid render error:', err)
        if (isMounted) {
          setError('Failed to render diagram. Please check syntax.')
          setIsLoading(false)
        }
      }
    }

    renderDiagram()

    return () => {
      isMounted = false
    }
  }, [chart, id])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center p-8">
        <p className="text-gray-400 text-sm">Rendering diagram...</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center p-8">
        <p className="text-gray-400 text-sm mb-4">{error}</p>
        <details className="text-xs text-gray-500 max-w-full overflow-auto">
          <summary className="cursor-pointer hover:text-gray-400">View syntax</summary>
          <pre className="mt-2 p-4 border border-gray-700 bg-black whitespace-pre-wrap break-all">
            {chart}
          </pre>
        </details>
      </div>
    )
  }

  return (
    <div 
      ref={containerRef} 
      className="w-full flex items-center justify-center mermaid-container"
      style={{
        // Ensure SVG elements use white stroke
        ['--mermaid-stroke' as any]: '#ffffff',
        ['--mermaid-fill' as any]: '#000000',
      }}
    />
  )
}
