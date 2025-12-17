"""
Worker agents: Sales, Verification, Underwriting, Sanction.
Each agent uses Ollama with Gemma 3B model to generate responses based on their role.
"""
import ollama
import re
import os
from typing import Dict, Any, Optional, List, Union
from enum import Enum
from pydantic import BaseModel, Field

from models.schemas import Customer, LoanApplication, AgentType, LoanStatus
from agents.state import AgentState
from models.mock_data import get_customer
from services.underwriting import underwrite_loan
from services.pdf_generator import generate_sanction_letter
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Model configuration
MODEL_NAME = "gemma:2b"  # Using 2B model as it's more widely available

# Initialize Ollama client
try:
    # Check if model is available, if not, pull it
    models_list = ollama.list()
    available_models = [model.get('name') for model in models_list.get('models', []) if isinstance(model, dict)]
    
    if MODEL_NAME not in available_models:
        print(f"Downloading {MODEL_NAME} model...")
        ollama.pull(MODEL_NAME)
    
    print(f"Using Ollama with model: {MODEL_NAME}")
    
    # Test the model with a simple prompt
    print("Testing Ollama connection...")
    response = ollama.generate(model=MODEL_NAME, prompt="Test connection")
    print("Ollama connection successful!")
    
except Exception as e:
    print(f"Error initializing Ollama: {e}")
    print("Please make sure Ollama is running (run 'ollama serve' in a separate terminal)")
    raise


def sales_agent(state: AgentState) -> AgentState:
    """
    Sales Agent: Collects loan amount from the user using Gemini API, then asks for PAN verification.
    Uses Gemini API for dynamic responses instead of predefined messages.
    """
    customer = state.get("customer")
    loan_application = state.get("loan_application") or LoanApplication(
        customer_name=customer.name if customer else "Unknown"
    )
    
    user_message = state["current_message"].strip()
    messages = state.get("messages", [])
    
    # Build conversation context
    conversation_history = ""
    for msg in messages[-5:]:  # Last 5 messages for context
        role = msg.get("role", "user")
        content = msg.get("content", "")
        conversation_history += f"{role.capitalize()}: {content}\n"
    
    # Check if this is the first message (greeting)
    is_first_message = len(messages) == 0 or (len(messages) == 1 and messages[0].get("role") == "user")
    
    # Extract loan amount and tenure from conversation using pattern matching
    import re
    
    # Extract loan amount if not already set
    if not loan_application.loan_amount:
        # First, clean the message to handle cases like '75,000' or '75k' or '0.75 lakh'
        clean_message = user_message.lower().replace(' ', '').replace(',', '')
        
        # Try to match different number formats
        amount_match = re.search(r'(?:₹|rs|inr)?\s*(\d+(?:\.\d+)?)\s*(k|thousand|lakh|lac|cr|crore)?\b', user_message.lower())
        
        if amount_match:
            try:
                amount = float(amount_match.group(1))
                unit = amount_match.group(2) if amount_match.group(2) else ''
                
                # Debug the match
                print(f"[Amount Parse] Raw match - Amount: {amount}, Unit: '{unit}'")
                
                # Convert based on unit
                if unit in ['lakh', 'lac']:
                    loan_application.loan_amount = amount * 100000
                    print(f"[Amount Parse] Converted {amount} {unit} to {loan_application.loan_amount} rupees")
                elif unit in ['k', 'thousand']:
                    loan_application.loan_amount = amount * 1000
                    print(f"[Amount Parse] Converted {amount} {unit} to {loan_application.loan_amount} rupees")
                elif unit in ['cr', 'crore']:
                    loan_application.loan_amount = amount * 10000000
                    print(f"[Amount Parse] Converted {amount} {unit} to {loan_application.loan_amount} rupees")
                else:
                    # If no unit, check if it's a large number that might be missing a unit
                    if amount > 1000:  # If it's a large number, assume it's in rupees
                        loan_application.loan_amount = amount
                        print(f"[Amount Parse] Assuming {amount} is in rupees")
                    else:
                        # For small numbers without units, assume it's in the original message's unit
                        if 'lakh' in user_message.lower() or 'lac' in user_message.lower():
                            loan_application.loan_amount = amount * 100000
                            print(f"[Amount Parse] Found 'lakh' in message, converted {amount} to {loan_application.loan_amount} rupees")
                        elif 'thousand' in user_message.lower() or 'k' in user_message.lower():
                            loan_application.loan_amount = amount * 1000
                            print(f"[Amount Parse] Found 'thousand' in message, converted {amount} to {loan_application.loan_amount} rupees")
                        elif 'crore' in user_message.lower() or 'cr' in user_message.lower():
                            loan_application.loan_amount = amount * 10000000
                            print(f"[Amount Parse] Found 'crore' in message, converted {amount} to {loan_application.loan_amount} rupees")
                        else:
                            # Default to rupees if no unit found
                            loan_application.loan_amount = amount
                            print(f"[Amount Parse] No unit found, using {amount} as rupees")
                
                print(f"[Sales Agent] Extracted loan amount: {loan_application.loan_amount} (from: {amount} {unit or 'rupees'})")
                
                # Sanity check - if amount seems too large, ask for confirmation
                if loan_application.loan_amount > 1000000 and not any(unit in ['lakh', 'lac', 'cr', 'crore'] for unit in [amount_match.group(2) or '']):
                    print(f"[Sales Agent] Warning: Large loan amount detected: {loan_application.loan_amount}")
                    
            except Exception as e:
                print(f"[Sales Agent] Error parsing loan amount: {e}")
                loan_application.loan_amount = None
    
    # Extract loan tenure if amount is set but tenure isn't
    if loan_application.loan_amount and not loan_application.tenure_months:
        # Look for years (e.g., '5 years', '5y')
        years_match = re.search(r'(\d+)\s*(?:years?|y\b)', user_message.lower())
        if years_match:
            loan_application.tenure_months = int(years_match.group(1)) * 12
            print(f"[Sales Agent] Extracted loan tenure: {loan_application.tenure_months} months (from years)")
        else:
            # Look for months (e.g., '60 months', '60m')
            months_match = re.search(r'(\d+)\s*(?:months?|m\b)', user_message.lower())
            if months_match:
                loan_application.tenure_months = int(months_match.group(1))
                print(f"[Sales Agent] Extracted loan tenure: {loan_application.tenure_months} months")
    
    # If we have amount but not tenure, ensure we don't proceed to PAN yet
    if loan_application.loan_amount and not loan_application.tenure_months:
        state["next_agent"] = None  # Stay in sales agent to collect tenure
    
    # Check if we need to collect loan tenure
    needs_tenure = loan_application.loan_amount and not loan_application.tenure_months
    
    # System prompt for the model
    system_prompt = """You are a professional, persuasive loan sales executive for Tata Capital, a leading NBFC in India.
Your personality:
- Warm, friendly, and genuinely helpful
- Professional but conversational
- Enthusiastic about helping customers
- Uses natural, human language

Guidelines:
1. First, collect the loan amount in a friendly way if not provided
2. Once amount is provided, ask for loan tenure (in years or months)
3. Only after both amount and tenure are collected, ask for PAN number
4. Keep responses to 2-3 sentences, natural and conversational
5. Always be professional and BFSI-appropriate

Current Status:
- Loan amount: {'₹' + str(int(loan_application.loan_amount)) if loan_application.loan_amount else 'Not yet'}
- Loan tenure: {f"{loan_application.tenure_months} months" if loan_application.tenure_months else 'Not yet'}
- Need to collect tenure: {needs_tenure}
- Is first message: {is_first_message}"""
    
    # Format the conversation history for the prompt
    conversation_context = "\n".join([
        f"{msg.get('role', 'user').capitalize()}: {msg.get('content', '')}" 
        for msg in messages[-5:]  # Last 5 messages for context
    ])
    
    # Create the full prompt
    prompt = f"""{system_prompt}

Conversation History:
{conversation_context}

Current user message: {user_message}

Generate a natural, professional response:"""
    
    try:
        print(f"[Sales Agent] Generating response with Ollama...")
        
        # Generate response using Ollama
        response_obj = ollama.generate(
            model=MODEL_NAME,
            prompt=prompt,
            system=system_prompt,
            options={
                'temperature': 0.7,
                'top_p': 0.9,
                'max_tokens': 200,
                'stop': ['\n', 'User:', 'Assistant:']
            }
        )
        
        # Extract the response text
        response = response_obj.get('response', '').strip()
        
        # Clean up the response
        if response:
            # Remove any leading/trailing whitespace and quotes
            response = response.strip('"\'').strip()
            print(f"[Sales Agent] Generated response: {response[:100]}...")
        else:
            raise ValueError("Empty response from Ollama")
            
    except Exception as e:
        print(f"[Sales Agent] ERROR in processing: {type(e).__name__}: {e}")
        # Fallback response with more detailed error in development
        if os.getenv('ENVIRONMENT') == 'development':
            response = f"I'm having trouble connecting to our loan processing system. (Error: {str(e)})"
            if 'timeout' in str(e).lower():
                response += "\n\nThe request timed out. The model might be initializing. Please try again in a moment."
        else:
            response = "I'm having trouble connecting to our loan processing system. Please try again in a moment."
        
        if loan_application.loan_amount:
            response += f"\n\nI see you're interested in a loan of ₹{loan_application.loan_amount:,.0f}. Could you please confirm this amount?"
    
    state["agent_response"] = response
    state["loan_application"] = loan_application
    state["current_agent"] = AgentType.SALES
    
    # If we have loan amount, move to verification (PAN)
    if loan_application.loan_amount:
        state["next_agent"] = AgentType.VERIFICATION
    else:
        state["next_agent"] = None  # Wait for user response
    
    return state


def get_next_steps(loan_application: LoanApplication) -> str:
    """Helper function to generate next steps message."""
    if loan_application.loan_amount is not None and loan_application.pan_number is not None:
        return "I'll now proceed with the underwriting process. Please wait a moment..."
    return ""

def verification_agent(state: AgentState) -> AgentState:
    """
    Verification Agent: Handles PAN verification and document collection.
    Uses Ollama with Gemma 3B model for generating responses.
    """
    customer = state.get("customer")
    loan_application = state.get("loan_application")
    
    if not loan_application:
        loan_application = LoanApplication(customer_name=customer.name if customer else "Unknown")
        state["loan_application"] = loan_application
    
    user_message = state["current_message"].strip().lower()
    
    # Check if this is an offer acceptance
    if any(word in user_message for word in ['yes', 'accept', 'ok', 'okay', 'confirm', 'proceed']):
        state["agent_response"] = "Great! I've noted your acceptance. Let me process your application further."
        state["next_agent"] = AgentType.UNDERWRITING
        return state
        
    # Check for PAN number in the message
    pan_match = re.search(r'[A-Z]{5}[0-9]{4}[A-Z]', user_message.upper())
    
    if pan_match:
        pan_number = pan_match.group(0)
        # Update loan application with PAN
        loan_application.pan_number = pan_number
        # Request salary slip upload after PAN verification
        state["agent_response"] = (
            "Thank you for providing your PAN number. I've verified it successfully. "
            "To proceed with your loan application, please upload your latest salary slip. "
            "This is required for income verification."
        )
        state["next_agent"] = AgentType.UNDERWRITING
        state["needs_salary_slip"] = True
        return state
    
    user_message = state["current_message"].upper().strip()
    
    # Check if user wants to modify tenure (after initial offer)
    # This happens when we already have a tenure set and user mentions a different tenure
    tenure_match = re.search(r'(\d+)\s*(?:years?|yr)', state["current_message"].lower())
    if tenure_match and loan_application.tenure_months and loan_application.tenure_months > 0:
        # User wants to modify tenure
        new_tenure_years = int(tenure_match.group(1))
        new_tenure_months = new_tenure_years * 12
        interest_rate = 10.5  # 10.5% p.a.
        
        # Validate loan amount and tenure before calculation
        if loan_application.loan_amount is None or loan_application.loan_amount <= 0:
            state["agent_response"] = "I couldn't find a valid loan amount. Please provide the loan amount first."
            state["next_agent"] = AgentType.SALES  # Go back to sales agent to get loan amount
            return state
            
        if new_tenure_months <= 0:
            state["agent_response"] = "Please provide a valid loan tenure in years."
            state["next_agent"] = None  # Stay on verification agent
            return state
        
        # Calculate revised EMI with new tenure
        try:
            from services.underwriting import calculate_emi
            
            # Debug log the inputs
            print(f"[Verification] Calculating EMI with: Principal=₹{loan_application.loan_amount:,.2f}, "
                  f"Rate={interest_rate}%, Tenure={new_tenure_months} months")
            
            # Ensure loan amount is a valid number
            loan_amount = float(loan_application.loan_amount)
            
            emi = calculate_emi(
                principal=loan_amount,
                annual_rate=float(interest_rate),
                tenure_months=int(new_tenure_months)
            )
            
            print(f"[Verification] Calculated EMI: ₹{emi:,.2f}")
            
        except Exception as e:
            print(f"[Verification] Error calculating EMI: {e}")
            state["agent_response"] = "I encountered an error processing your request. Please try again."
            state["next_agent"] = None
            return state
        
        loan_application.tenure_months = new_tenure_months
        
        # Generate revised offer message matching screenshot style
        response = f"""Great! I've updated the tenure to {new_tenure_years} years. 🗓️ Revised offer: 💰 Loan Amount: ₹{loan_application.loan_amount:,.0f} 📈 Interest Rate: {interest_rate}% p.a. ⏰ Tenure: {new_tenure_years} years 💳 Monthly EMI: ₹{emi:,.2f} Does this work for you?"""
        
        state["agent_response"] = response
        state["loan_application"] = loan_application
        state["current_agent"] = AgentType.VERIFICATION
        state["next_agent"] = None  # Wait for user response
        return state
    
    # Extract PAN from message (simple pattern: 10 alphanumeric characters)
    pan_match = re.search(r'[A-Z]{5}\d{4}[A-Z]', user_message)
    
    if not pan_match:
        # If no valid PAN found, ask for it
        state["agent_response"] = "Please enter a valid PAN number (format: ABCDE1234F) for verification."
        state["next_agent"] = None  # Wait for PAN
        return state
    
    pan_number = pan_match.group(0)
    print(f"[Verification Agent] PAN verified: {pan_number}")
    
    # Calculate loan offer with default terms
    # Default: 2 years tenure, 10.5% interest rate (as per screenshot)
    default_tenure_years = 2
    default_interest_rate = 10.5
    
    try:
        from services.underwriting import calculate_emi
        
        # Debug log the inputs
        print(f"[Verification] Initial EMI calculation with: Principal=₹{loan_application.loan_amount:,.2f}, "
              f"Rate={default_interest_rate}%, Tenure={default_tenure_years * 12} months")
        
        # Ensure loan amount is a valid number
        loan_amount = float(loan_application.loan_amount)
        
        emi = calculate_emi(
            principal=loan_amount,
            annual_rate=float(default_interest_rate),
            tenure_months=int(default_tenure_years * 12)
        )
        
        print(f"[Verification] Initial EMI: ₹{emi:,.2f}")
        
    except Exception as e:
        print(f"[Verification] Error calculating initial EMI: {e}")
        emi = 0  # Fallback value
    
    # Use Gemini API to generate dynamic offer message
    system_prompt = """You are a verification agent for Tata Capital. You've just verified the customer's PAN number.
Present the loan offer professionally with the following details:
- PAN number (mention it was verified)
- Loan amount
- Interest rate
- Tenure
- Monthly EMI
- Ask if they accept or want to modify terms

Be professional, enthusiastic, and use emojis sparingly (✔, 💰). Keep it concise (2-3 sentences)."""
    
    context = f"""PAN Number: {pan_number} (verified)
Loan Amount: ₹{loan_application.loan_amount:,.0f}
Interest Rate: {interest_rate}% per annum
Tenure: {default_tenure_years} years
Monthly EMI: ₹{emi:,.2f}

Generate a professional loan offer message:"""
    
    prompt_text = f"{system_prompt}\n\n{context}"
    
    try:
        print(f"[Verification Agent] Calling Gemini API for dynamic offer message...")
        response_obj = llm.generate_content(
            prompt_text,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=200,
            )
        )
        
        response = response_obj.text.strip() if hasattr(response_obj, 'text') and response_obj.text else None
        
        if not response and hasattr(response_obj, 'candidates') and response_obj.candidates:
            candidate = response_obj.candidates[0]
            if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                response = candidate.content.parts[0].text.strip()
        
        if not response:
            # Fallback
            response = f"""Thank you for entering your valid PAN number ({pan_number}). ✔ Based on your profile, we can offer you a loan of ₹{loan_application.loan_amount:,.0f} with {interest_rate}% interest per annum and a tenure of {default_tenure_years} years. 💰 Monthly EMI: ₹{emi:,.2f} Do you accept this offer, or would you like to modify the terms?"""
        
        print(f"[Verification Agent] Generated response: {response[:100]}...")
    except Exception as e:
        print(f"[Verification Agent] ERROR calling Gemini: {type(e).__name__}: {e}")
        # Fallback
        response = f"""Thank you for entering your valid PAN number ({pan_number}). ✔ Based on your profile, we can offer you a loan of ₹{loan_application.loan_amount:,.0f} with {interest_rate}% interest per annum and a tenure of {default_tenure_years} years. 💰 Monthly EMI: ₹{emi:,.2f} Do you accept this offer, or would you like to modify the terms?"""
    
    state["agent_response"] = response
    state["loan_application"] = loan_application
    state["current_agent"] = AgentType.VERIFICATION
    state["next_agent"] = None  # Wait for user response (accept or modify)
    
    return state


def underwriting_agent(state: AgentState) -> AgentState:
    """
    Underwriting Agent: Applies business rules and makes loan decision.
    """
    print(f"[Underwriting] Starting underwriting agent")
    
    customer = state.get("customer")
    loan_application = state.get("loan_application", {})
    
    if not customer or not loan_application:
        print(f"[Underwriting] ERROR: Missing customer or loan application")
        state["agent_response"] = "Error: Missing customer or loan application details."
        state["next_agent"] = AgentType.MASTER
        return state
        
    # Convert to Pydantic model if it's a dict
    if isinstance(loan_application, dict):
        from models.schemas import LoanApplication
        loan_application = LoanApplication(**loan_application)
    
    if not loan_application.loan_amount:
        print(f"[Underwriting] ERROR: Missing loan amount")
        state["agent_response"] = "I couldn't find a valid loan amount. Please provide the loan amount first."
        state["next_agent"] = AgentType.SALES
        return state
    
    print(f"[Underwriting] Customer: {getattr(customer, 'name', 'Unknown')}, "
          f"Loan amount: {loan_application.loan_amount}, "
          f"Tenure: {getattr(loan_application, 'tenure_months', 'Not provided')}")
    
    try:
        from services.underwriting import underwrite_loan
        
        # Set default values if not provided
        if not hasattr(loan_application, 'tenure_months') or not loan_application.tenure_months:
            loan_application.tenure_months = 36  # Default to 3 years
            
        # Check if salary slip is required but not uploaded
        if state.get("needs_salary_slip") and not loan_application.salary_slip_uploaded:
            loan_application.status = LoanStatus.NEEDS_SALARY_SLIP
            state["next_agent"] = None
            state["status"] = LoanStatus.NEEDS_SALARY_SLIP
            state["agent_response"] = (
                "To proceed with your loan application, we need to verify your income. "
                "Please upload your latest salary slip for verification."
            )
            # Store the updated state
            state["loan_application"] = loan_application
            return state
        
        # Run underwriting
        result = underwrite_loan(
            customer=customer,
            loan_application=loan_application
        )
        
        # Update loan application status based on result
        # LoanStatus is already imported at the top of the file
        
        if result.approved:
            loan_application.status = LoanStatus.APPROVED
            state["next_agent"] = AgentType.SANCTION
            state["agent_response"] = (
                "Great news! Your loan application has been approved. "
                f"Your EMI will be ₹{result.emi:,.2f} per month. "
                "I'll now generate your sanction letter."
            )
        elif result.needs_salary_slip:
            loan_application.status = LoanStatus.NEEDS_SALARY_SLIP
            state["next_agent"] = None
            state["agent_response"] = (
                "To proceed with your loan application, we need to verify your income. "
                "Please upload your latest salary slip for verification."
            )
        else:
            loan_application.status = LoanStatus.REJECTED
            state["next_agent"] = None
            state["agent_response"] = (
                f"I'm sorry, but your loan application has been rejected. {result.reason}"
            )
        
        # Store updated loan application in state
        state["loan_application"] = loan_application
        
    except Exception as e:
        print(f"[Underwriting] Error: {str(e)}")
        state["agent_response"] = "I'm sorry, there was an error processing your loan application. Please try again later."
        state["next_agent"] = None
    
    return state
    if tenure_months <= 0:
        state["agent_response"] = "Please provide a valid loan tenure in years."
        state["next_agent"] = AgentType.VERIFICATION
        return state
    
    # Calculate EMI first to ensure it works
    try:
        # Just test the calculation, we'll do it again in underwrite_loan
        emi = calculate_emi(
            principal=float(loan_application.loan_amount or 0),
            annual_rate=10.5,  # Default interest rate
            tenure_months=tenure_months
        )
    except Exception as e:
        print(f"[Underwriting] Error in EMI calculation: {str(e)}")
        state["agent_response"] = "I encountered an error calculating the loan terms. Please check the loan amount and try again."
        state["next_agent"] = AgentType.SALES
        return state
    
    # If we get here, proceed with underwriting
    result = underwrite_loan(
        customer=customer,
        loan_amount=loan_application.loan_amount,
        tenure_months=tenure_months,
        uploaded_salary_slip=state.get("salary_slip_uploaded", False)
    )
    
    print(f"[Underwriting] Result - Approved: {result.approved}, Needs salary slip: {result.needs_salary_slip}")
    print(f"[Underwriting] Reason: {result.reason}")
    
    state["underwriting_result"] = {
        "approved": result.approved,
        "reason": result.reason,
        "needs_salary_slip": result.needs_salary_slip,
        "emi": result.emi,
        "emi_percentage": result.emi_percentage_of_salary
    }
    
    # Use Gemini API to generate dynamic response based on underwriting result
    system_prompt = """You are an underwriting agent for Tata Capital, a leading NBFC in India.
Your role is to communicate loan decisions professionally and clearly.

Guidelines:
- If loan is approved: Celebrate the approval, mention EMI details, and inform about sanction letter
- If salary slip is needed: Politely explain why it's needed and ask them to upload it. Be clear and helpful.
- If loan is rejected: Be empathetic, explain the reason clearly, and provide guidance for future

Always be professional, empathetic, and BFSI-appropriate."""
    
    # Format EMI and percentage only if they exist
    emi_text = f"₹{result.emi:,.0f}" if result.emi is not None else "Not calculated"
    emi_percentage_text = f"{result.emi_percentage_of_salary:.1f}%" if result.emi_percentage_of_salary is not None else "Not calculated"
    
    context = f"""Underwriting Result:
- Approved: {result.approved}
- Needs Salary Slip: {result.needs_salary_slip}
- Reason: {result.reason}
- Loan Amount: ₹{loan_application.loan_amount:,.0f}
- EMI: {emi_text} per month
- EMI Percentage: {emi_percentage_text} of salary

Generate a professional, empathetic response:"""
    
    prompt_text = f"{system_prompt}\n\n{context}"
    
    try:
        print(f"[Underwriting] Calling Ollama for dynamic response...")
        response_obj = ollama.generate(
            model=MODEL_NAME,
            prompt=prompt_text,
            options={
                'temperature': 0.7,
                'num_predict': 200
            }
        )
        
        # Handle response from Ollama
        response = response_obj.get('response', '').strip()
        
        if not response:
            raise ValueError("Empty response from Ollama")
            
        print(f"[Underwriting] Generated response: {response[:100]}...")
            
    except Exception as e:
        print(f"[Underwriting] Error calling Ollama: {str(e)}")
        # Fallback response
        if result.approved:
            response = f"Great news! Your loan application for ₹{loan_application.loan_amount:,.0f} has been approved. "
            if result.emi:
                response += f"Your estimated EMI would be ₹{result.emi:,.0f} per month. "
            response += "We'll prepare your sanction letter shortly."
            emi_info = f" Your EMI will be ₹{result.emi:,.0f} per month ({result.emi_percentage_of_salary:.1f}% of your salary)." if result.emi else ""
            response = f"Great news! Your loan has been approved.{emi_info} I'll now generate your sanction letter."
        elif result.needs_salary_slip:
            response = f"I see you're looking for ₹{loan_application.loan_amount:,.0f}, which is above your pre-approved limit. To proceed with your loan application, I'll need to verify your income. Could you please upload your latest salary slip? This will help us assess your loan eligibility and get you the best terms possible."
        else:
            response = f"I'm sorry, but your loan application has been rejected. {result.reason}"
    
    # Set status and next agent based on result
    if result.approved:
        state["status"] = LoanStatus.APPROVED
        state["next_agent"] = AgentType.SANCTION
        print(f"[Underwriting] Loan APPROVED, moving to sanction agent")
    elif result.needs_salary_slip:
        state["status"] = LoanStatus.NEEDS_SALARY_SLIP
        state["needs_salary_slip"] = True
        state["next_agent"] = None  # End workflow, wait for salary slip upload
        print(f"[Underwriting] Needs salary slip, waiting for upload")
    else:
        state["status"] = LoanStatus.REJECTED
        state["next_agent"] = None  # End workflow
        print(f"[Underwriting] Loan REJECTED")
    
    state["agent_response"] = response
    state["current_agent"] = AgentType.UNDERWRITING
    return state


def sanction_agent(state: AgentState) -> AgentState:
    """
    Sanction Agent: Generates the loan sanction letter as a PDF.
    """
    from services.pdf_generator import generate_sanction_letter
    from models.schemas import Customer
    
    try:
        loan_application = state.get("loan_application")
        customer_data = state.get("customer", {})
        
        if not loan_application:
            raise ValueError("Missing loan application data")
        
        # Create a Customer object with required fields
        customer = Customer(
            name=getattr(loan_application, 'customer_name', 'Customer'),
            age=30,  # Default age if not provided
            city=getattr(customer_data, 'city', 'Unknown'),
            credit_score=getattr(customer_data, 'credit_score', 0),
            salary=0,  # Not used in the PDF
            pre_approved_limit=0  # Default value
        )
        
        # Generate PDF sanction letter
        filepath = generate_sanction_letter(
            customer=customer,
            loan_application=loan_application
        )
        
        # Get EMI for the response message
        from services.underwriting import calculate_emi
        loan_amount = float(loan_application.loan_amount) if loan_application.loan_amount is not None else 0
        interest_rate = float(loan_application.interest_rate) if loan_application.interest_rate is not None else 12.5
        tenure_months = int(loan_application.tenure_months) if loan_application.tenure_months is not None else 36
        
        emi = calculate_emi(
            principal=loan_amount,
            annual_rate=interest_rate,
            tenure_months=tenure_months
        )
        
        # Update state with PDF path and metadata
        state["sanction_letter_path"] = filepath
        state["status"] = "approved"  # This is important for the frontend to update the UI
        state["agent"] = "sanction"   # This tells the frontend which agent is responding
        state["agent_response"] = (
            "✅ Congratulations! Your loan has been approved.\n\n"
            f"• Loan Amount: ₹{float(getattr(loan_application, 'loan_amount', 0)):,.2f}\n"
            f"• EMI: ₹{emi:,.2f} per month\n"
            f"• Tenure: {getattr(loan_application, 'tenure_months', 36)} months\n\n"
            "Your sanction letter has been generated. You can download it using the link below."
        )
        
    except Exception as e:
        error_msg = f"Error generating sanction letter: {str(e)}"
        print(error_msg)
        state["agent_response"] = "We encountered an error generating your sanction letter. Please try again later."
        
    state["next_agent"] = None
    return state