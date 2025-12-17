"""
Data models for the loan chatbot system.
"""
from typing import Optional, List
from pydantic import BaseModel
from enum import Enum


class AgentType(str, Enum):
    """Types of agents in the system."""
    MASTER = "master"
    SALES = "sales"
    VERIFICATION = "verification"
    UNDERWRITING = "underwriting"
    SANCTION = "sanction"


class LoanStatus(str, Enum):
    """Loan application status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    NEEDS_SALARY_SLIP = "needs_salary_slip"


class Customer(BaseModel):
    """Customer data model."""
    name: str
    age: int
    city: str
    credit_score: int
    pre_approved_limit: float
    salary: float


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str  # "user" or "assistant"
    content: str
    agent: Optional[str] = None  # Which agent responded


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    message: str
    session_id: Optional[str] = None
    customer_name: Optional[str] = None  # For demo, we'll identify customer by name


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    response: str
    agent: str
    status: Optional[LoanStatus] = None
    needs_salary_slip: bool = False
    session_id: str
    sanction_letter_path: Optional[str] = None  # Path to sanction letter if available


class UnderwritingResult(BaseModel):
    """Result of underwriting decision."""
    approved: bool
    reason: str
    needs_salary_slip: bool = False
    emi: Optional[float] = None
    emi_percentage_of_salary: Optional[float] = None


class LoanApplication(BaseModel):
    """Loan application state."""
    customer_name: Optional[str] = None
    mobile_number: Optional[str] = None
    loan_amount: Optional[float] = None
    tenure_months: Optional[int] = None
    interest_rate: float = 12.5  # Default interest rate
    status: LoanStatus = LoanStatus.PENDING
    salary_slip_uploaded: bool = False
    sanction_letter_path: Optional[str] = None
    pan_number: Optional[str] = None
    salary_slip_path: Optional[str] = None
    monthly_income: Optional[float] = None
    credit_score: Optional[int] = None
    emi: Optional[float] = None
    consent_given: bool = False
    kyc_verified: bool = False
