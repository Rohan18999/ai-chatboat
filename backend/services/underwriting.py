"""
Underwriting service for loan applications.
"""
from typing import Optional
from models.schemas import Customer, LoanApplication, UnderwritingResult

def calculate_emi(principal: float, annual_rate: float, tenure_months: int) -> float:
    """
    Calculate EMI for a loan.
    
    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (e.g., 10.5 for 10.5%)
        tenure_months: Loan tenure in months
        
    Returns:
        float: EMI amount
    """
    # Add input validation
    if principal is None or annual_rate is None or tenure_months is None:
        raise ValueError("Principal, annual_rate, and tenure_months must be provided")
        
    if principal <= 0 or tenure_months <= 0:
        raise ValueError("Principal and tenure_months must be positive numbers")
        
    try:
        print(f"[EMI Calc] Input - Principal: ₹{principal:,.2f}, Annual Rate: {annual_rate}%, Tenure: {tenure_months} months")
        
        # Ensure the rate is in decimal form (e.g., 10.5% -> 0.105)
        if annual_rate > 1.0:  # If rate is in percentage (e.g., 10.5)
            annual_rate = annual_rate / 100.0
            print(f"[EMI Calc] Converted rate from percentage: {annual_rate:.6f}")
            
        # Calculate monthly interest rate (as a decimal)
        monthly_rate = annual_rate / 12.0
        print(f"[EMI Calc] Monthly rate: {monthly_rate:.8f}")
        
        # EMI formula: P * r * (1 + r)^n / ((1 + r)^n - 1)
        # Where: P = principal, r = monthly interest rate, n = number of payments
        
        # Calculate (1 + r)^n
        temp = pow(1 + monthly_rate, tenure_months)
        print(f"[EMI Calc] (1 + r)^n: {temp:.8f}")
        
        # Calculate numerator: P * r * (1 + r)^n
        numerator = principal * monthly_rate * temp
        print(f"[EMI Calc] Numerator: {numerator:,.2f}")
        
        # Calculate denominator: (1 + r)^n - 1
        denominator = temp - 1
        print(f"[EMI Calc] Denominator: {denominator:.8f}")
        
        # Handle potential division by zero or other calculation errors
        if denominator <= 0:
            print("[EMI Calc] Error: Invalid denominator in EMI calculation")
            return 0
            
        emi = numerator / denominator
        print(f"[EMI Calc] Raw EMI: {emi:,.2f}")
        
        # Round to 2 decimal places for currency
        emi_rounded = round(emi, 2)
        print(f"[EMI Calc] Rounded EMI: ₹{emi_rounded:,.2f}")
        
        # Sanity check - EMI should not exceed the loan amount
        if emi_rounded > principal:
            print(f"[EMI Calc] Warning: EMI ({emi_rounded:,.2f}) exceeds principal ({principal:,.2f}). Check calculation.")
            
        return emi_rounded
    except (ValueError, ZeroDivisionError) as e:
        raise ValueError(f"Error calculating EMI: {str(e)}")

def underwrite_loan(customer: Customer, loan_application: LoanApplication) -> UnderwritingResult:
    """
    Underwrite a loan application.
    Always requires salary slip verification for loan approval.
    """
    try:
        # Debug log the input values
        print(f"[Underwriting] Loan amount: {getattr(loan_application, 'loan_amount', 'Not set')}")
        print(f"[Underwriting] Customer salary: {getattr(customer, 'salary', 'Not set')}")
        print(f"[Underwriting] Monthly income: {getattr(loan_application, 'monthly_income', 'Not set')}")
        
        # Validate inputs
        if not hasattr(loan_application, 'loan_amount') or loan_application.loan_amount is None:
            return UnderwritingResult(
                approved=False,
                reason="Loan amount not provided",
                needs_salary_slip=False
            )
            
        # Ensure loan amount is a valid number
        try:
            loan_amount = float(loan_application.loan_amount)
            if loan_amount <= 0:
                return UnderwritingResult(
                    approved=False,
                    reason="Loan amount must be greater than zero",
                    needs_salary_slip=False
                )
            # Update the loan amount in case it was a string
            loan_application.loan_amount = loan_amount
        except (TypeError, ValueError):
            return UnderwritingResult(
                approved=False,
                reason="Invalid loan amount format",
                needs_salary_slip=False
            )
        
        if not loan_application.tenure_months or loan_application.tenure_months <= 0:
            return UnderwritingResult(
                approved=False,
                reason="Invalid loan tenure",
                needs_salary_slip=False
            )
        
        # Set default values if not provided
        if not hasattr(loan_application, 'interest_rate') or loan_application.interest_rate is None:
            loan_application.interest_rate = 12.5  # Default interest rate
            
        # Ensure we have valid values for EMI calculation
        if not hasattr(loan_application, 'interest_rate') or loan_application.interest_rate is None:
            loan_application.interest_rate = 12.5  # Default interest rate
            
        if not hasattr(loan_application, 'tenure_months') or not loan_application.tenure_months:
            loan_application.tenure_months = 36  # Default to 3 years
        
        # Debug log before EMI calculation
        print(f"[Underwriting] Calculating EMI with: Principal=₹{loan_application.loan_amount:,.2f}, "
              f"Rate={loan_application.interest_rate}%, Tenure={loan_application.tenure_months} months")
        
        # Calculate EMI
        emi = calculate_emi(
            principal=float(loan_application.loan_amount),  # Ensure it's a float
            annual_rate=float(loan_application.interest_rate),
            tenure_months=int(loan_application.tenure_months)
        )
        
        print(f"[Underwriting] Calculated EMI: ₹{emi:,.2f}")
        
        # Always require salary slip for any loan amount
        if not loan_application.salary_slip_uploaded:
            return UnderwritingResult(
                approved=False,
                reason="Salary slip verification required",
                needs_salary_slip=True,
                emi=emi,
                emi_percentage_of_salary=None
            )
        
        # Basic underwriting rules
        emi_percentage = None
        customer_salary = getattr(customer, 'salary', 0) or getattr(loan_application, 'monthly_income', 0)
        
        if customer_salary and customer_salary > 0:
            emi_percentage = (emi / customer_salary) * 100
            
            # If EMI is more than 50% of salary, reject the application
            if emi_percentage > 50:
                return UnderwritingResult(
                    approved=False,
                    reason=f"EMI (₹{emi:,.2f}) exceeds 50% of your monthly income (₹{customer_salary:,.2f})",
                    needs_salary_slip=False,
                    emi=emi,
                    emi_percentage_of_salary=emi_percentage
                )
        else:
            # If we don't have salary information, use a basic rule of thumb
            # Assuming a minimum monthly income of 2x EMI for small loans
            min_required_income = emi * 2
            if min_required_income > 30000:  # For larger loans, require salary slip
                return UnderwritingResult(
                    approved=False,
                    reason="Salary information not available. Please upload a valid salary slip for verification.",
                    needs_salary_slip=True,
                    emi=emi,
                    emi_percentage_of_salary=None
                )
        
        # If we get here, the loan is approved
        return UnderwritingResult(
            approved=True,
            reason="Loan approved",
            needs_salary_slip=False,
            emi=emi,
            emi_percentage_of_salary=emi_percentage
        )
        
    except Exception as e:
        return UnderwritingResult(
            approved=False,
            reason=f"Underwriting error: {str(e)}",
            needs_salary_slip=False
        )