'use client'

import { Message, UploadedFile } from '@/lib/types'
import { formatTimestamp } from '@/lib/utils'
import { FileText, X, Download } from 'lucide-react'
import { motion } from 'framer-motion'
import { formatFileSize } from '@/lib/utils'
import { Button } from './ui/button'

interface MessageBubbleProps {
  message: Message
}

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user'

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      className={`flex w-full ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div className={`flex max-w-[80%] md:max-w-[70%] ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start gap-2`}>
        <div
          className={`rounded-2xl px-4 py-3 ${
            isUser
              ? 'bg-primary text-primary-foreground rounded-br-sm'
              : 'bg-muted text-foreground rounded-bl-sm'
          }`}
        >
          <div className="text-sm whitespace-pre-wrap break-words">
            {message.content}
          </div>
          
          {message.files && message.files.length > 0 && (
            <div className="mt-3 space-y-2">
              {message.files.map((file) => (
                <FilePreview key={file.id} file={file} />
              ))}
            </div>
          )}
          
          {message.sanctionLetterPath && !isUser && (
            <div className="mt-3">
              <DownloadButton sessionId={message.sanctionLetterPath} />
            </div>
          )}
          
          <div
            className={`text-xs mt-2 opacity-70 ${
              isUser ? 'text-right' : 'text-left'
            }`}
          >
            {formatTimestamp(message.timestamp)}
          </div>
        </div>
      </div>
    </motion.div>
  )
}

function FilePreview({ file }: { file: UploadedFile }) {
  return (
    <div className="flex items-center gap-2 p-2 bg-background/50 rounded-lg">
      <FileText className="w-4 h-4 flex-shrink-0" />
      <div className="flex-1 min-w-0">
        <p className="text-xs font-medium truncate">{file.name}</p>
        <p className="text-xs opacity-70">{formatFileSize(file.size)}</p>
      </div>
      {file.url && (
        <a
          href={file.url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-xs underline hover:opacity-80"
        >
          View
        </a>
      )}
    </div>
  )
}

function DownloadButton({ sessionId }: { sessionId: string }) {
  const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'
  
  const handleDownload = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/download-sanction?session_id=${sessionId}`)
      if (!response.ok) {
        throw new Error('Failed to download sanction letter')
      }
      
      // Get the blob and create download link
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `sanction_letter_${sessionId}.pdf`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    } catch (error) {
      console.error('[Download] Error:', error)
      alert('Failed to download sanction letter. Please try again.')
    }
  }
  
  return (
    <Button
      onClick={handleDownload}
      className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
      size="sm"
    >
      <Download className="w-4 h-4 mr-2" />
      Download Sanction Letter
    </Button>
  )
}

