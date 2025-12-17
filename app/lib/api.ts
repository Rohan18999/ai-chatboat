import config from "../config";

interface ApiResponse<T> {
  data?: T;
  error?: {
    message: string;
    details?: any;
  };
}

export async function apiRequest<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<ApiResponse<T>> {
  try {
    const url = `${config.apiBaseUrl}${endpoint}`;

    const response = await fetch(url, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      return {
        error: {
          message: errorData.detail || "An error occurred",
          details: errorData,
        },
      };
    }

    const data = await response.json().catch(() => ({}));
    return { data };
  } catch (error) {
    console.error("API request failed:", error);
    return {
      error: {
        message: "Network error",
        details: error,
      },
    };
  }
}

// Chat API
export const chatApi = {
  async sendMessage(
    message: string,
    sessionId?: string,
    customerName?: string
  ) {
    return apiRequest(config.endpoints.chat, {
      method: "POST",
      body: JSON.stringify({
        message,
        session_id: sessionId,
        customer_name: customerName,
      }),
    });
  },

  async uploadSalarySlip(file: File, sessionId: string) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("session_id", sessionId);

    return apiRequest(config.endpoints.uploadSalarySlip, {
      method: "POST",
      body: formData,
      // Don't set Content-Type header - let the browser set it with the correct boundary
      headers: {},
    });
  },

  async downloadSanctionLetter(sessionId: string) {
    const response = await fetch(
      `${config.apiBaseUrl}${config.endpoints.downloadSanctionLetter(
        sessionId
      )}`,
      { method: "GET" }
    );

    if (!response.ok) {
      throw new Error("Failed to download sanction letter");
    }

    return await response.blob();
  },

  async getSessionStatus(sessionId: string) {
    return apiRequest(config.endpoints.getSessionStatus(sessionId));
  },
};
