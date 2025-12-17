"""
State management for LangGraph agent workflow.
"""
from typing import TypedDict, Optional
from models.schemas import Customer, LoanApplication, AgentType, LoanStatus


class AgentState(TypedDict):
    """
    State that flows through the LangGraph workflow.
    """
    # Customer information
    customer: Optional[Customer]
    customer_name: Optional[str]
    
    # Loan application details
    loan_application: Optional[LoanApplication]
    
    # Conversation context
    messages: list  # List of chat messages
    current_message: str  # Latest user message
    agent_response: str  # Latest agent response
    
    # Agent tracking
    current_agent: AgentType
    next_agent: Optional[AgentType]
    
    # Workflow control
    status: LoanStatus
    needs_salary_slip: bool
    salary_slip_uploaded: bool
    
    # Results
    underwriting_result: Optional[dict]
    sanction_letter_path: Optional[str]
    
    # Session
    session_id: str

