"""
FastAPI backend for the loan chatbot.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from models.schemas import LoanStatus
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import Optional, Dict, Any
import os
import uuid
from pathlib import Path
from dotenv import load_dotenv
from models.schemas import LoanApplication, LoanStatus, AgentType

# Load environment variables from .env file
load_dotenv()

# Check for required environment variables
required_vars = []  # No required vars for Ollama
missing_vars = [var for var in required_vars if not os.getenv(var)]
if missing_vars:
    raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")

from models.schemas import ChatRequest, ChatResponse, LoanStatus
from agents.master_agent import agent_graph
from agents.state import AgentState
from models.schemas import AgentType
from models.mock_data import get_customer, list_customer_names

app = FastAPI(title="Loan Chatbot API", version="1.0.0")

# CORS middleware (allow frontend to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session storage (for demo)
sessions: dict[str, AgentState] = {}


def initialize_session(session_id: str, customer_name: Optional[str] = None) -> AgentState:
    """Initialize a new session state."""
    if session_id not in sessions:
        customer = get_customer(customer_name or "Rajesh Kumar")
        sessions[session_id] = AgentState(
            customer=customer,
            customer_name=customer.name,
            loan_application=None,
            messages=[],
            current_message="",
            agent_response="",
            current_agent=AgentType.MASTER,
            next_agent=AgentType.SALES,
            status=LoanStatus.PENDING,
            needs_salary_slip=False,
            salary_slip_uploaded=False,
            underwriting_result=None,
            sanction_letter_path=None,
            session_id=session_id
        )
    return sessions[session_id]


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "Loan Chatbot API is running",
        "available_customers": list_customer_names()
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint - processes user messages through the agent workflow.
    """
    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())
    print(f"[Chat] Processing message for session: {session_id}")
    print(f"[Chat] Message: {request.message}")
    
    state = initialize_session(session_id, request.customer_name)
    
    # Update state with new message
    state["current_message"] = request.message
    state["messages"].append({"role": "user", "content": request.message})
    
    # If workflow ended previously (next_agent was None), reset to start from master
    if state.get("next_agent") is None and state.get("current_agent") != AgentType.MASTER:
        # Resume from where we left off - if we need salary slip, stay in underwriting state
        # Otherwise, start fresh from master
        if state.get("needs_salary_slip") and not state.get("salary_slip_uploaded"):
            # Still waiting for salary slip, don't reset
            pass
        else:
            # Reset to master to start fresh workflow
            state["current_agent"] = AgentType.MASTER
            state["next_agent"] = AgentType.SALES
    
    # Run agent workflow
    try:
        print(f"[Chat] Current agent: {state.get('current_agent')}, Next agent: {state.get('next_agent')}")
        print(f"[Chat] Salary slip uploaded: {state.get('salary_slip_uploaded')}")
        
        # Execute the graph with recursion limit
        # Note: Some LangGraph versions require configurable dict even if not using checkpointer
        final_state = agent_graph.invoke(
            state, 
            config={
                "recursion_limit": 50,
                "configurable": {}  # Empty configurable to avoid checkpointer requirement
            }
        )
        
        # Extract response
        agent_response = final_state.get("agent_response", "I'm processing your request...")
        current_agent = final_state.get("current_agent", AgentType.MASTER)
        
        print(f"[Chat] Agent response from: {current_agent.value}")
        print(f"[Chat] Response: {agent_response[:100]}...")
        print(f"[Chat] Status: {final_state.get('status')}")
        print(f"[Chat] Next agent: {final_state.get('next_agent')}")
        
        # Update session state
        sessions[session_id] = final_state
        
        # Determine status
        status = final_state.get("status", LoanStatus.PENDING)
        needs_salary_slip = final_state.get("needs_salary_slip", False)
        sanction_letter_path = final_state.get("sanction_letter_path")
        
        # Add agent response to messages
        final_state["messages"].append({
            "role": "assistant",
            "content": agent_response,
            "agent": current_agent.value
        })
        
        return ChatResponse(
            response=agent_response,
            agent=current_agent.value,
            status=status,
            needs_salary_slip=needs_salary_slip,
            session_id=session_id,
            sanction_letter_path=sanction_letter_path
        )
    
    except Exception as e:
        print(f"[Chat] ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # More detailed error for debugging
        error_detail = str(e)
        error_type = type(e).__name__
        
        # Handle specific error cases
        if "timed out" in error_detail.lower():
            error_detail = "The request to our AI service timed out. Please try again in a moment."
        elif "connection" in error_detail.lower():
            error_detail = "Unable to connect to the AI service. Please check if the service is running."
        elif "model" in error_detail.lower():
            error_detail = "Error loading the AI model. Please try again or contact support."
        
        # Return structured error response
        return JSONResponse(
            status_code=500,  # Using direct status code instead of status.HTTP_500_INTERNAL_SERVER_ERROR
            content={
                "detail": "An error occurred while processing your request",
                "error": error_detail,
                "type": error_type,
                "status": "error"
            }
        )


@app.post("/upload-salary-slip")
async def upload_salary_slip(session_id: str, file: UploadFile = File(...)):
    """
    Upload salary slip PDF for verification.
    """
    print(f"[Upload] Received salary slip upload for session: {session_id}")
    
    if session_id not in sessions:
        print(f"[Upload] ERROR: Session {session_id} not found")
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Create uploads directory
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    
    # Save file
    filepath = upload_dir / f"{session_id}_{file.filename}"
    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)
    
    print(f"[Upload] File saved to: {filepath}")
    
    # Update session state
    state = sessions[session_id]
    
    # Initialize loan application if it doesn't exist
    if "loan_application" not in state or state["loan_application"] is None:
        state["loan_application"] = LoanApplication()
    
    # Get loan application with type checking
    loan_application = state["loan_application"]
    if not isinstance(loan_application, LoanApplication):
        print(f"[Upload] ERROR: Invalid loan application type")
        raise HTTPException(status_code=500, detail="Invalid loan application data")
    
    # Update loan application with salary slip info
    loan_application.salary_slip_uploaded = True
    loan_application.salary_slip_path = str(filepath)
    
    # Try to extract salary from the uploaded file (simplified example)
    try:
        # In a real application, you would use OCR or another method to extract salary
        # For now, we'll use a simple pattern match as an example
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read().lower()
            
            # Look for salary patterns like "Total: ₹50,000" or "Net Salary: 50000"
            import re
            salary_matches = re.findall(r'(?:salary|net|total|amount)[: ]+[₹]?\s*(\d+(?:[,\d]+)*(?:\.\d+)?)', content)
            if salary_matches:
                # Take the largest number found as the salary
                max_salary = max(float(s.replace(',', '')) for s in salary_matches)
                if max_salary > 0:
                    # If the number seems too large (annual salary), convert to monthly
                    if max_salary > 100000:  # If more than 1 lakh, assume it's annual
                        max_salary = max_salary / 12
                    loan_application.monthly_income = max_salary
                    print(f"[Upload] Extracted monthly income: ₹{max_salary:,.2f}")
    except Exception as e:
        print(f"[Upload] Error extracting salary from payslip: {e}")
    
    # If we couldn't extract salary, set a default based on loan amount
    if not hasattr(loan_application, 'monthly_income') or not loan_application.monthly_income:
        # Default to 3x the EMI as a safe estimate
        if hasattr(loan_application, 'emi') and loan_application.emi:
            loan_application.monthly_income = loan_application.emi * 3
            print(f"[Upload] Using default monthly income estimate: ₹{loan_application.monthly_income:,.2f}")
    
    print(f"[Upload] Salary slip uploaded flag set to True")
    
    # Check if we have loan application details
    if not hasattr(loan_application, 'loan_amount') or not loan_application.loan_amount:
        print(f"[Upload] WARNING: No loan application found, cannot run underwriting")
        return {
            "message": "Salary slip uploaded successfully. Please provide loan details first.",
            "status": state.get("status"),
            "underwriting_result": None
        }
    
    # Re-run underwriting with salary slip
    print(f"[Upload] Triggering underwriting agent with salary slip...")
    from agents.worker_agents import underwriting_agent
    
    # Set current agent to underwriting for proper routing
    state["current_agent"] = AgentType.UNDERWRITING
    state["current_message"] = "Salary slip uploaded, please proceed with underwriting"
    
    # Run underwriting agent
    state = underwriting_agent(state)
    sessions[session_id] = state
    
    # Get loan application with type checking
    loan_application = state.get("loan_application")
    if not isinstance(loan_application, LoanApplication):
        print(f"[Upload] ERROR: Invalid loan application type after underwriting")
        raise HTTPException(status_code=500, detail="Invalid loan application data after underwriting")
    
    # Initialize underwriting_result based on the state
    underwriting_result = {
        "approved": state.get("status") == LoanStatus.APPROVED,
        "needs_salary_slip": state.get("needs_salary_slip", False),
        "reason": ""
    }
    
    # Set appropriate reason based on status
    status = state.get("status")
    if status == LoanStatus.APPROVED:
        underwriting_result["reason"] = "Loan approved"
    elif status == LoanStatus.REJECTED:
        underwriting_result["reason"] = "Loan application rejected"
    elif status == LoanStatus.NEEDS_SALARY_SLIP:
        underwriting_result["reason"] = "Salary slip verification required"
    
    # Add EMI information if available
    if hasattr(loan_application, 'emi') and loan_application.emi is not None:
        underwriting_result["emi"] = float(loan_application.emi)
    
    state["underwriting_result"] = underwriting_result
    
    print(f"[Upload] Underwriting completed. Approved: {state.get('underwriting_result', {}).get('approved', False)}")
    print(f"[Upload] Next agent: {state.get('next_agent')}")
    print(f"[Upload] Status: {state.get('status')}")
    
    # If approved, trigger sanction agent automatically
    if state.get("status") == LoanStatus.APPROVED and state.get("next_agent") == AgentType.SANCTION:
        print(f"[Upload] Loan approved, triggering sanction agent...")
        from agents.worker_agents import sanction_agent
        state = sanction_agent(state)
        sessions[session_id] = state
        print(f"[Upload] Sanction letter generated: {state.get('sanction_letter_path')}")
    
    return {
        "message": "Salary slip uploaded successfully",
        "status": state.get("status"),
        "underwriting_result": state.get("underwriting_result"),
        "agent_response": state.get("agent_response"),  # Include agent response
        "sanction_letter_path": state.get("sanction_letter_path")
    }


@app.get("/download-sanction")
async def download_sanction(session_id: str):
    """
    Download the generated sanction letter PDF.
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = sessions[session_id]
    sanction_path = state.get("sanction_letter_path")
    
    if not sanction_path or not Path(sanction_path).exists():
        raise HTTPException(status_code=404, detail="Sanction letter not found")
    
    return FileResponse(
        sanction_path,
        media_type="application/pdf",
        filename=Path(sanction_path).name
    )


@app.get("/session/{session_id}/status")
async def get_session_status(session_id: str):
    """
    Get current session status.
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    state = sessions[session_id]
    return {
        "session_id": session_id,
        "status": state.get("status"),
        "needs_salary_slip": state.get("needs_salary_slip", False),
        "salary_slip_uploaded": state.get("salary_slip_uploaded", False),
        "sanction_letter_available": state.get("sanction_letter_path") is not None,
        "loan_application": state.get("loan_application")
    }


@app.get("/health", status_code=200)
async def health_check():
    """Health check endpoint for monitoring"""
    try:
        # Simple health check - just return OK if the server is running
        return {
            "status": "ok",
            "version": "1.0.0",
            "ai_service": "ollama",
            "model": "gemma:2b"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "message": f"Health check failed: {str(e)}",
                "status": "unhealthy",
                "error": str(e),
                "type": type(e).__name__
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=os.getenv('ENVIRONMENT') == 'development',
        log_level="info"
    )

