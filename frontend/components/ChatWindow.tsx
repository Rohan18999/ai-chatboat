"use client";

import { useState, useRef, useEffect } from "react";
import {
  Send,
  Loader2,
  FileText,
  X,
  Bot,
  Paperclip,
  Sparkles,
  Upload,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";
import { cn, formatFileSize } from "@/lib/utils";
import MessageBubble from "./MessageBubble";
import { Message, UploadedFile } from "@/lib/types";
import { motion, AnimatePresence } from "framer-motion";

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  onSendMessage: (content: string, files?: UploadedFile[]) => Promise<void>;
  onFileUpload: (file: File) => Promise<UploadedFile | null>;
}

export default function ChatWindow({
  messages,
  isLoading,
  onSendMessage,
  onFileUpload,
}: ChatWindowProps) {
  const [input, setInput] = useState("");
  const [pendingFiles, setPendingFiles] = useState<UploadedFile[]>([]);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSend = async () => {
    if ((!input.trim() && pendingFiles.length === 0) || isLoading) return;

    const content = input.trim() || "Please process the uploaded file.";
    const filesToSend = [...pendingFiles];

    setInput("");
    setPendingFiles([]);

    await onSendMessage(
      content,
      filesToSend.length > 0 ? filesToSend : undefined
    );
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleFileSelect = async (file: File) => {
    const uploadedFile = await onFileUpload(file);
    if (uploadedFile) {
      setPendingFiles((prev) => [...prev, uploadedFile]);
    }
  };

  const handleRemoveFile = (fileId: string) => {
    setPendingFiles((prev) => prev.filter((f) => f.id !== fileId));
  };

  return (
    <div className="flex flex-col h-full bg-background/50">
      {/* Messages Area */}
      <ScrollArea className="flex-1 p-4 md:p-6">
        <div className="max-w-3xl mx-auto w-full space-y-6">
          {messages.length === 0 ? (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex flex-col items-center justify-center min-h-[60vh] text-center p-6"
            >
              <div className="relative mb-8">
                <div className="absolute -inset-4 bg-primary/10 rounded-full blur-xl opacity-50"></div>
                <div className="relative w-20 h-20 rounded-2xl bg-gradient-to-br from-primary to-primary/80 flex items-center justify-center shadow-lg">
                  <Sparkles className="w-10 h-10 text-white" />
                </div>
              </div>
              <h2 className="text-2xl md:text-3xl font-bold tracking-tight mb-3 bg-clip-text text-transparent bg-gradient-to-r from-foreground to-foreground/70">
                Welcome to Loan Assistant
              </h2>
              <p className="text-muted-foreground max-w-md text-pretty">
                I'm here to help you with your loan application. Upload your
                documents or ask questions to get started.
              </p>
              {/* File Upload Section */}
              <div className="mt-8 w-full max-w-md">
                <div
                  className="border-2 border-dashed border-muted rounded-lg p-6 text-center cursor-pointer hover:border-primary/50 hover:bg-muted/10 transition-colors"
                  onClick={() =>
                    document.getElementById("file-upload")?.click()
                  }
                >
                  <input
                    id="file-upload"
                    type="file"
                    className="hidden"
                    accept=".pdf"
                    onChange={(e) =>
                      e.target.files?.[0] && handleFileSelect(e.target.files[0])
                    }
                  />
                  <div className="flex flex-col items-center justify-center space-y-2">
                    <div className="p-3 rounded-full bg-primary/10 mb-2">
                      <Upload className="h-6 w-6 text-primary" />
                    </div>
                    <h3 className="font-medium">Upload your documents</h3>
                    <p className="text-sm text-muted-foreground">
                      Drag & drop PDF files here, or click to browse
                    </p>
                    <p className="text-xs text-muted-foreground mt-2">
                      Supported formats: .pdf (max 10MB)
                    </p>
                  </div>
                </div>
              </div>
            </motion.div>
          ) : (
            <div className="space-y-6">
              {messages.map((message) => (
                <MessageBubble key={message.id} message={message} />
              ))}
            </div>
          )}

          {isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex items-start gap-3 max-w-3xl w-full"
            >
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center">
                <Bot className="w-4 h-4 text-primary" />
              </div>
              <div className="bg-muted rounded-2xl rounded-tl-none px-4 py-3 max-w-[80%]">
                <div className="flex items-center space-x-2">
                  <Loader2 className="w-4 h-4 animate-spin text-muted-foreground" />
                  <span className="text-sm text-muted-foreground">
                    Processing your request...
                  </span>
                </div>
              </div>
            </motion.div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="border-t bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/80 px-4 py-3">
        <div className="max-w-3xl mx-auto">
          {/* Pending Files */}
          <AnimatePresence>
            {pendingFiles.length > 0 && (
              <motion.div
                initial={{ height: 0, opacity: 0, y: -10 }}
                animate={{ height: "auto", opacity: 1, y: 0 }}
                exit={{ height: 0, opacity: 0, y: -10 }}
                className="mb-3 overflow-hidden"
              >
                <div className="flex flex-wrap gap-2">
                  {pendingFiles.map((file) => (
                    <motion.div
                      key={file.id}
                      initial={{ opacity: 0, scale: 0.9 }}
                      animate={{ opacity: 1, scale: 1 }}
                      exit={{ opacity: 0, scale: 0.9 }}
                      className="flex items-center gap-2 bg-muted/80 hover:bg-muted px-3 py-1.5 rounded-full text-sm border transition-colors"
                    >
                      <FileText className="h-4 w-4 text-muted-foreground flex-shrink-0" />
                      <span className="max-w-[120px] truncate text-xs font-medium">
                        {file.name}
                      </span>
                      <span className="text-xs text-muted-foreground">
                        {formatFileSize(file.size)}
                      </span>
                      <button
                        onClick={() => handleRemoveFile(file.id)}
                        className="text-muted-foreground hover:text-destructive transition-colors"
                        aria-label={`Remove ${file.name}`}
                      >
                        <X className="h-3.5 w-3.5" />
                      </button>
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Message Input */}
          <div className="relative flex items-end gap-2">
            {/* File Upload Button */}
            <Tooltip>
              <TooltipTrigger asChild>
                <Button
                  variant="ghost"
                  size="icon"
                  className="rounded-full h-10 w-10 text-muted-foreground hover:text-foreground"
                  disabled={isLoading}
                  onClick={() =>
                    document.getElementById("file-upload")?.click()
                  }
                >
                  <Paperclip className="h-5 w-5" />
                  <span className="sr-only">Upload file</span>
                </Button>
              </TooltipTrigger>
              <TooltipContent side="top">Upload document (PDF)</TooltipContent>
            </Tooltip>

            {/* Hidden file input */}
            <input
              id="file-upload"
              type="file"
              className="hidden"
              accept=".pdf"
              onChange={(e) =>
                e.target.files?.[0] && handleFileSelect(e.target.files[0])
              }
            />

            {/* Message Input */}
            <div className="relative flex-1">
              <Textarea
                ref={inputRef}
                placeholder="Ask about loans, rates, or upload documents..."
                className="min-h-[44px] max-h-32 resize-none pr-12 py-3 rounded-2xl"
                value={input}
                onChange={(e: React.ChangeEvent<HTMLTextAreaElement>) =>
                  setInput(e.target.value)
                }
                onKeyDown={handleKeyPress}
                disabled={isLoading}
                rows={1}
              />
              <div className="absolute right-2 bottom-2">
                <Button
                  size="icon"
                  className={cn(
                    "h-8 w-8 rounded-full transition-all duration-200",
                    input.trim() || pendingFiles.length > 0
                      ? "bg-primary text-primary-foreground hover:bg-primary/90 shadow-md"
                      : "bg-muted text-muted-foreground"
                  )}
                  onClick={handleSend}
                  disabled={
                    isLoading || (!input.trim() && pendingFiles.length === 0)
                  }
                >
                  {isLoading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Send className="h-4 w-4" />
                  )}
                  <span className="sr-only">Send message</span>
                </Button>
              </div>
            </div>
          </div>

          <p className="text-xs text-muted-foreground text-center mt-2">
            Loan Assistant may produce inaccurate information about people,
            places, or facts.
          </p>
        </div>
      </div>
    </div>
  );
}
