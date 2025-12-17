'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Loader2, FileText, X } from 'lucide-react'
import { Button } from './ui/button'
import { Input } from './ui/input'
import MessageBubble from './MessageBubble'
import FileUploader from './FileUploader'
import { Message, UploadedFile } from '@/lib/types'
import { motion } from 'framer-motion'
import { formatFileSize } from '@/lib/utils'

interface ChatWindowProps {
  messages: Message[]
  isLoading: boolean
  onSendMessage: (content: string, files?: UploadedFile[]) => Promise<void>
  onFileUpload: (file: File) => Promise<UploadedFile | null>
}

export default function ChatWindow({
  messages,
  isLoading,
  onSendMessage,
  onFileUpload,
}: ChatWindowProps) {
  const [input, setInput] = useState('')
  const [pendingFiles, setPendingFiles] = useState<UploadedFile[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, isLoading])

  const handleSend = async () => {
    if ((!input.trim() && pendingFiles.length === 0) || isLoading) return

    const content = input.trim() || 'Please process the uploaded file.'
    const filesToSend = [...pendingFiles]
    
    setInput('')
    setPendingFiles([])
    
    await onSendMessage(content, filesToSend.length > 0 ? filesToSend : undefined)
  }

  const handleKeyPress = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleFileSelect = async (file: File) => {
    const uploadedFile = await onFileUpload(file)
    if (uploadedFile) {
      setPendingFiles((prev) => [...prev, uploadedFile])
    }
  }

  const handleRemoveFile = (fileId: string) => {
    setPendingFiles((prev) => prev.filter((f) => f.id !== fileId))
  }

  return (
    <div className="flex flex-col h-full">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4">
        {messages.length === 0 && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex flex-col items-center justify-center h-full text-center"
          >
            <div className="w-16 h-16 rounded-full bg-primary/10 flex items-center justify-center mb-4">
              <Send className="w-8 h-8 text-primary" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Welcome to Loan Assistant</h3>
            <p className="text-muted-foreground max-w-md">
              I'm here to help you with your loan application. Ask me anything or upload your salary slip to get started.
            </p>
          </motion.div>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex items-start gap-2 mb-4"
          >
            <div className="bg-muted rounded-2xl rounded-bl-sm px-4 py-3">
              <div className="flex items-center gap-2">
                <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />
                <span className="text-sm text-muted-foreground">Thinking...</span>
              </div>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t bg-background p-4 md:p-6">
        {pendingFiles.length > 0 && (
          <div className="mb-3 space-y-2">
            {pendingFiles.map((file) => (
              <motion.div
                key={file.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex items-center gap-2 p-2 bg-muted rounded-lg"
              >
                <FileText className="w-4 h-4 text-muted-foreground flex-shrink-0" />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium truncate">{file.name}</p>
                  <p className="text-xs text-muted-foreground">
                    {formatFileSize(file.size)}
                  </p>
                </div>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-6 w-6"
                  onClick={() => handleRemoveFile(file.id)}
                  disabled={isLoading}
                >
                  <X className="w-3 h-3" />
                </Button>
              </motion.div>
            ))}
          </div>
        )}
        
        <div className="flex items-end gap-2">
          <div className="flex-1">
            <Input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message..."
              disabled={isLoading}
              className="min-h-[44px]"
            />
          </div>
          <Button
            onClick={handleSend}
            disabled={isLoading || (!input.trim() && pendingFiles.length === 0)}
            size="icon"
            className="h-11 w-11"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </Button>
        </div>
        
        <div className="mt-2">
          <FileUploader
            onFileSelect={handleFileSelect}
            disabled={isLoading}
          />
        </div>
      </div>
    </div>
  )
}

