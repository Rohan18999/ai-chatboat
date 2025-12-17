import { NextRequest, NextResponse } from 'next/server'

// Mock responses based on message content
const getMockResponse = (message: string, hasFiles: boolean): string => {
  const lowerMessage = message.toLowerCase()

  // TODO: Replace with actual LLM/Agent orchestration
  // This will integrate with the Master Agent that coordinates:
  // - Sales Agent
  // - Verification Agent
  // - Underwriting Agent
  // - Sanction Letter Agent

  if (hasFiles) {
    return `Thank you for uploading your salary slip. I've received your document and forwarded it to our verification team for review. 

I can see the following details from your document:
- Document verified successfully
- Processing for underwriting review

Is there anything specific about your loan application you'd like to know?`
  }

  if (lowerMessage.includes('hello') || lowerMessage.includes('hi')) {
    return `Hello! I'm your loan sales assistant. I'm here to help you with your loan application process. 

How can I assist you today? You can:
- Ask questions about loan products
- Upload your salary slip for verification
- Check your application status
- Get information about interest rates and eligibility`
  }

  if (lowerMessage.includes('interest') || lowerMessage.includes('rate')) {
    return `Our current interest rates vary based on the loan type and your profile:

**Personal Loans:**
- Starting from 10.99% p.a.
- Flexible tenure: 12-60 months

**Home Loans:**
- Starting from 8.50% p.a.
- Tenure up to 30 years

Would you like me to check your eligibility for a specific loan amount?`
  }

  if (lowerMessage.includes('eligibility') || lowerMessage.includes('qualify')) {
    return `To determine your eligibility, I'll need some information:

1. **Monthly Income** - Please share your net monthly salary
2. **Employment Type** - Salaried or Self-employed?
3. **Credit Score** - Do you know your current credit score?
4. **Loan Amount** - What loan amount are you looking for?

You can also upload your salary slip, and I'll help assess your eligibility automatically.`
  }

  if (lowerMessage.includes('status') || lowerMessage.includes('application')) {
    return `Based on your current journey:

✅ **Sales Inquiry** - Completed
🔄 **Document Verification** - In Progress
⏳ **Underwriting** - Pending
⏳ **Sanction Letter** - Pending

Your application is currently being reviewed by our verification team. We'll update you once the verification is complete.

Would you like to upload any additional documents?`
  }

  if (lowerMessage.includes('document') || lowerMessage.includes('upload')) {
    return `You can upload the following documents:

**Required Documents:**
- Salary slip (last 3 months)
- Bank statements (last 6 months)
- Identity proof (Aadhaar/PAN)
- Address proof

**How to upload:**
- Click the upload button below
- Select your PDF file
- I'll process it and guide you through the next steps

Please upload your salary slip to get started!`
  }

  // Default response
  return `I understand you're interested in learning more about our loan products. 

I can help you with:
- Loan eligibility and interest rates
- Document requirements
- Application process
- Status updates

Feel free to ask me any specific questions, or upload your salary slip to begin the verification process.`
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json()
    const { message, files } = body

    // TODO: Integrate with Master Agent orchestration
    // This endpoint will:
    // 1. Receive user message
    // 2. Route to appropriate agent (Sales/Verification/Underwriting/Sanction)
    // 3. Process with LLM
    // 4. Return agent response
    // 5. Update journey steps based on conversation state

    // Simulate API delay
    await new Promise((resolve) => setTimeout(resolve, 1000 + Math.random() * 1000))

    const response = getMockResponse(message, files && files.length > 0)

    return NextResponse.json({
      response,
      timestamp: new Date().toISOString(),
      // TODO: Add agent metadata
      // agent: 'sales-agent',
      // journeyStep: 'verification',
    })
  } catch (error) {
    console.error('Error in sendMessage API:', error)
    return NextResponse.json(
      { error: 'Failed to process message' },
      { status: 500 }
    )
  }
}

