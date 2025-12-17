import { NextRequest, NextResponse } from "next/server";

interface UploadResponse {
  message: string;
  file_path: string;
  session_id: string;
  needs_verification: boolean;
  error?: string;
}

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();
    const file = formData.get("file") as File;
    const sessionId = formData.get("sessionId") as string;

    if (!file) {
      return NextResponse.json({ error: "No file provided" }, { status: 400 });
    }

    // Validate file type
    if (file.type !== "application/pdf") {
      return NextResponse.json(
        { error: "Only PDF files are allowed" },
        { status: 400 }
      );
    }

    // Validate file size (max 10MB)
    const maxSize = 10 * 1024 * 1024; // 10MB
    if (file.size > maxSize) {
      return NextResponse.json(
        { error: "File size exceeds 10MB limit" },
        { status: 400 }
      );
    }

    // Get the backend URL from environment variables or use default
    const backendUrl = process.env.BACKEND_URL || "http://localhost:8000";

    // Convert file to FormData for sending to FastAPI
    const formDataToSend = new FormData();
    formDataToSend.append("file", file);
    formDataToSend.append("session_id", sessionId);

    // Call the FastAPI backend
    const response = await fetch(`${backendUrl}/upload-salary-slip`, {
      method: "POST",
      body: formDataToSend,
      // Don't set Content-Type header - let the browser set it with the correct boundary
    });

    if (!response.ok) {
      const errorData = await response.json();
      console.error("Backend upload error:", errorData);
      return NextResponse.json(
        { error: errorData.detail || "Failed to process file upload" },
        { status: response.status }
      );
    }

    const data: UploadResponse = await response.json();

    return NextResponse.json({
      message: data.message,
      filePath: data.file_path,
      sessionId: data.session_id,
      needsVerification: data.needs_verification,
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    console.error("Error in uploadSalarySlip API:", error);
    return NextResponse.json(
      {
        error: "Failed to process file upload",
        details: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 500 }
    );
  }
}
