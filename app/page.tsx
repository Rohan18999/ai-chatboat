'use client'

import { useState, useEffect } from 'react'
import ChatWindow from '@/components/ChatWindow'
import Sidebar from '@/components/Sidebar'
import { Message, LoanJourneyStep, UploadedFile } from '@/lib/types'
import { motion } from 'framer-motion'

const DUMMY_CUSTOMER_NAME = 'Rajesh Kumar'

const INITIAL_JOURNEY_STEPS: LoanJourneyStep[] = [
  {
    id: 'sales',
    label: 'Sales Inquiry',
    status: 'active',
    description: 'Initial consultation',
  },
  {
    id: 'verification',
    label: 'Document Verification',
    status: 'pending',
    description: 'Reviewing documents',
  },
  {
    id: 'underwriting',
    label: 'Underwriting',
    status: 'pending',
    description: 'Risk assessment',
  },
  {
    id: 'sanction',
    label: 'Sanction Letter',
    status: 'pending',
    description: 'Final approval',
  },
]

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [journeySteps, setJourneySteps] = useState<LoanJourneyStep[]>(INITIAL_JOURNEY_STEPS)

  const handleSendMessage = async (content: string, files?: UploadedFile[]) => {
    // Add user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      content,
      role: 'user',
      timestamp: new Date(),
      files: files,
    }

    setMessages((prev) => [...prev, userMessage])
    setIsLoading(true)

    try {
      // Call mock API
      const response = await fetch('/api/sendMessage', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: content,
          files: files?.map((f) => f.id),
        }),
      })

      const data = await response.json()

      // Add assistant response
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        content: data.response,
        role: 'assistant',
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, assistantMessage])

      // TODO: Update journey steps based on conversation progress
      // This will be handled by the backend/agent system later
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        content: 'Sorry, I encountered an error. Please try again.',
        role: 'assistant',
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (file: File): Promise<UploadedFile | null> => {
    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch('/api/uploadSalarySlip', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error('Upload failed')
      }

      const data = await response.json()
      return data.file
    } catch (error) {
      console.error('Error uploading file:', error)
      return null
    }
  }

  return (
    <div className="flex h-screen bg-background overflow-hidden">
      {/* Sidebar */}
      <Sidebar customerName={DUMMY_CUSTOMER_NAME} journeySteps={journeySteps} />

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <motion.header
          initial={{ y: -20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          className="border-b bg-card px-4 md:px-6 py-4"
        >
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-primary flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-lg">TC</span>
            </div>
            <div>
              <h1 className="text-lg font-semibold">Loan Sales Assistant</h1>
              <p className="text-xs text-muted-foreground">AI-powered loan consultation</p>
            </div>
          </div>
        </motion.header>

        {/* Chat Window */}
        <div className="flex-1 overflow-hidden">
          <ChatWindow
            messages={messages}
            isLoading={isLoading}
            onSendMessage={handleSendMessage}
            onFileUpload={handleFileUpload}
          />
        </div>
      </div>
    </div>
  )
}

