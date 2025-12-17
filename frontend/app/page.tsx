"use client";

import { useState, useEffect } from "react";
import ChatWindow from "@/components/ChatWindow";
import Sidebar from "@/components/Sidebar";
import { Message, LoanJourneyStep, UploadedFile } from "@/lib/types";
import { motion } from "framer-motion";

const DUMMY_CUSTOMER_NAME = "Rajesh Kumar";
const BACKEND_URL =
  process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

const INITIAL_JOURNEY_STEPS: LoanJourneyStep[] = [
  {
    id: "sales",
    label: "Sales Inquiry",
    status: "active",
    description: "Initial consultation",
  },
  {
    id: "verification",
    label: "Document Verification",
    status: "pending",
    description: "Reviewing documents",
  },
  {
    id: "underwriting",
    label: "Underwriting",
    status: "pending",
    description: "Risk assessment",
  },
  {
    id: "sanction",
    label: "Sanction Letter",
    status: "pending",
    description: "Final approval",
  },
];

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [journeySteps, setJourneySteps] = useState<LoanJourneyStep[]>(
    INITIAL_JOURNEY_STEPS
  );
  const [sessionId, setSessionId] = useState<string | null>(null);

  const handleSendMessage = async (content: string, files?: UploadedFile[]) => {
    // Add user message
    const userMessage: Message = {
      id: `user-${Date.now()}`,
      content,
      role: "user",
      timestamp: new Date(),
      files: files,
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);

    try {
      console.log("[Chat] Sending message:", content, "Session:", sessionId);

      // Call backend API
      const response = await fetch(`${BACKEND_URL}/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: content,
          session_id: sessionId,
          customer_name: DUMMY_CUSTOMER_NAME,
        }),
      });

      if (!response.ok) {
        const errorData = await response
          .json()
          .catch(() => ({ detail: response.statusText }));
        console.error("[Chat] Backend error:", errorData);
        throw new Error(
          errorData.detail || `Backend error: ${response.statusText}`
        );
      }

      const data = await response.json();
      console.log("[Chat] Received response:", data);

      // Store session ID if provided
      if (data.session_id && !sessionId) {
        setSessionId(data.session_id);
        console.log("[Chat] Session ID set:", data.session_id);
      }

      // Add assistant response
      const assistantMessage: Message = {
        id: `assistant-${Date.now()}`,
        content: data.response,
        role: "assistant",
        timestamp: new Date(),
        sanctionLetterPath:
          data.sanction_letter_path && sessionId ? sessionId : undefined, // Store sessionId if sanction letter is ready
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Update journey steps based on status
      if (data.status) {
        updateJourneySteps(data.status, data.agent);
      }
    } catch (error) {
      console.error("[Chat] Error sending message:", error);
      const errorDetail =
        error instanceof Error ? error.message : "Unknown error";
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        content: `Sorry, I encountered an error: ${errorDetail}. Please check the backend logs or try again.`,
        role: "assistant",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const updateJourneySteps = (status: string, agent?: string) => {
    setJourneySteps((prev) => {
      const updated = [...prev];

      // Update based on agent
      if (agent === "sales") {
        updated[0].status = "active";
      } else if (agent === "verification") {
        updated[0].status = "completed";
        updated[1].status = "active";
      } else if (agent === "underwriting") {
        updated[1].status = "completed";
        updated[2].status = "active";
      } else if (agent === "sanction") {
        updated[2].status = "completed";
        updated[3].status = "active";
      }

      // Update based on status
      if (status === "approved") {
        updated[2].status = "completed";
        updated[3].status = "completed"; // Mark sanction as completed when approved
      } else if (status === "rejected") {
        updated[2].status = "completed";
      }

      return updated;
    });
  };

  const handleFileUpload = async (file: File): Promise<UploadedFile | null> => {
    try {
      console.log("[Upload] Starting salary slip upload, Session:", sessionId);

      if (!sessionId) {
        console.error("[Upload] No session ID available");
        throw new Error(
          "Session not initialized. Please start a conversation first."
        );
      }

      const formData = new FormData();
      formData.append("file", file);

      // Call backend upload endpoint
      const response = await fetch(
        `${BACKEND_URL}/upload-salary-slip?session_id=${sessionId}`,
        {
          method: "POST",
          body: formData,
        }
      );

      if (!response.ok) {
        const errorData = await response
          .json()
          .catch(() => ({ detail: "Upload failed" }));
        throw new Error(errorData.detail || "Upload failed");
      }

      const data = await response.json();
      console.log("[Upload] Upload successful:", data);

      // Create uploaded file object
      const uploadedFile: UploadedFile = {
        id: `file-${Date.now()}`,
        name: file.name,
        type: file.type,
        size: file.size,
        url: "", // Backend doesn't return URL in current implementation
        uploadedAt: new Date(),
      };

      // Show agent response from backend (includes underwriting result)
      if (data.agent_response) {
        const assistantMessage: Message = {
          id: `assistant-${Date.now()}`,
          content: data.agent_response,
          role: "assistant",
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, assistantMessage]);
        updateJourneySteps(data.status || "pending", "underwriting");

        // If approved and sanction letter is ready, show download button
        if (data.status === "approved" && data.sanction_letter_path) {
          // Update the last message to include download button
          setMessages((prev) => {
            const updated = [...prev];
            if (
              updated.length > 0 &&
              updated[updated.length - 1].role === "assistant"
            ) {
              updated[updated.length - 1] = {
                ...updated[updated.length - 1],
                sanctionLetterPath: sessionId, // Store sessionId for download
              };
            }
            return updated;
          });
          updateJourneySteps("approved", "sanction");
        }
      } else {
        // Fallback: Show verification message and trigger underwriting
        const verificationMessage: Message = {
          id: `assistant-${Date.now()}`,
          content:
            "Thank you for uploading your salary slip. Processing for underwriting now...",
          role: "assistant",
          timestamp: new Date(),
        };
        setMessages((prev) => [...prev, verificationMessage]);

        // Trigger underwriting by sending a continuation message
        setTimeout(async () => {
          await handleSendMessage("Please proceed with underwriting");
        }, 1000);
      }

      return uploadedFile;
    } catch (error) {
      console.error("[Upload] Error uploading file:", error);
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        content:
          error instanceof Error
            ? error.message
            : "Failed to upload file. Please try again.",
        role: "assistant",
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMessage]);
      return null;
    }
  };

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
              <span className="text-primary-foreground font-bold text-lg">
                TC
              </span>
            </div>
            <div>
              <h1 className="text-lg font-semibold">Loan Sales Assistant</h1>
              <p className="text-xs text-muted-foreground">
                AI-powered loan consultation
              </p>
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
  );
}
