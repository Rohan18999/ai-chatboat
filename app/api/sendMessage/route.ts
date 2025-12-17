import { NextRequest, NextResponse } from "next/server";

export interface ChatResponse {
  response: string;
  agent: string;
  status: string;
  needs_salary_slip: boolean;
  session_id: string;
  sanction_letter_path?: string;
  error?: string;
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { message, sessionId, customerName } = body;

    if (!message) {
      return NextResponse.json(
        { error: "Message is required" },
        { status: 400 }
      );
    }

    // Get the backend URL from environment variables or use default
    const backendUrl = process.env.BACKEND_URL || "http://localhost:8000";

    // Call the FastAPI backend
    const response = await fetch(`${backendUrl}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
        customer_name: customerName,
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      console.error("Backend error:", errorData);
      return NextResponse.json(
        { error: errorData.detail || "Failed to process message" },
        { status: response.status }
      );
    }

    const data: ChatResponse = await response.json();

    return NextResponse.json({
      response: data.response,
      agent: data.agent,
      status: data.status,
      needsSalarySlip: data.needs_salary_slip,
      sessionId: data.session_id,
      sanctionLetterPath: data.sanction_letter_path,
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    console.error("Error in sendMessage API:", error);
    return NextResponse.json(
      {
        error: "Failed to process message",
        details: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 500 }
    );
  }
}
