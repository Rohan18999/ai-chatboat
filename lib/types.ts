export interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  files?: UploadedFile[];
}

export interface UploadedFile {
  id: string;
  name: string;
  type: string;
  size: number;
  url: string;
  uploadedAt: Date;
}

export interface LoanJourneyStep {
  id: string;
  label: string;
  status: 'completed' | 'active' | 'pending';
  description?: string;
}

export interface ChatState {
  messages: Message[];
  isLoading: boolean;
  currentStep: string;
}

