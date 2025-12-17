// Backend API configuration
export const config = {
  // Base URL for the FastAPI backend
  apiBaseUrl: process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000",

  // API endpoints
  endpoints: {
    chat: "/chat",
    uploadSalarySlip: "/upload-salary-slip",
    downloadSanctionLetter: (sessionId: string) =>
      `/download-sanction-letter/${sessionId}`,
    getSessionStatus: (sessionId: string) => `/session/${sessionId}/status`,
  },

  // Default timeout for API requests (in milliseconds)
  requestTimeout: 30000,

  // Maximum file size for uploads (10MB)
  maxFileSize: 10 * 1024 * 1024,

  // Allowed file types for upload
  allowedFileTypes: ["application/pdf"],
} as const;

export default config;
