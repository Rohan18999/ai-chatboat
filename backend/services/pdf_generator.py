"""
PDF generation for sanction letters using WeasyPrint.
"""
from datetime import datetime
from pathlib import Path
from models.schemas import Customer, LoanApplication
from services.underwriting import calculate_emi


def generate_sanction_letter(
    customer: Customer,
    loan_application: LoanApplication,
    output_dir: str = "sanction_letters"
) -> str:
    """
    Generate a PDF sanction letter and return the file path.
    """
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(exist_ok=True)
    
    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sanction_{customer.name.replace(' ', '_')}_{timestamp}.pdf"
    filepath = Path(output_dir) / filename
    
    # Calculate EMI
    emi = calculate_emi(loan_application.loan_amount, 12.0, loan_application.tenure_months)
    
    # Generate HTML content
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 2cm;
            }}
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
            }}
            .header {{
                text-align: center;
                border-bottom: 3px solid #2563eb;
                padding-bottom: 20px;
                margin-bottom: 30px;
            }}
            .header h1 {{
                color: #2563eb;
                margin: 0;
            }}
            .content {{
                margin: 20px 0;
            }}
            .section {{
                margin: 20px 0;
            }}
            .section-title {{
                font-weight: bold;
                color: #1e40af;
                margin-top: 20px;
                margin-bottom: 10px;
            }}
            .details {{
                background-color: #f3f4f6;
                padding: 15px;
                border-radius: 5px;
                margin: 10px 0;
            }}
            .footer {{
                margin-top: 40px;
                text-align: center;
                font-size: 12px;
                color: #666;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 15px 0;
            }}
            table td {{
                padding: 8px;
                border-bottom: 1px solid #ddd;
            }}
            table td:first-child {{
                font-weight: bold;
                width: 40%;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>LOAN SANCTION LETTER</h1>
            <p>Tata Capital Financial Services Limited</p>
        </div>
        
        <div class="content">
            <p><strong>Date:</strong> {datetime.now().strftime("%d %B %Y")}</p>
            
            <div class="section">
                <p>Dear <strong>{customer.name}</strong>,</p>
                <p>We are pleased to inform you that your loan application has been <strong>APPROVED</strong>.</p>
            </div>
            
            <div class="section">
                <div class="section-title">Loan Details:</div>
                <div class="details">
                    <table>
                        <tr>
                            <td>Loan Amount:</td>
                            <td>₹{loan_application.loan_amount:,.2f}</td>
                        </tr>
                        <tr>
                            <td>Tenure:</td>
                            <td>{loan_application.tenure_months} months</td>
                        </tr>
                        <tr>
                            <td>Interest Rate:</td>
                            <td>12% per annum</td>
                        </tr>
                        <tr>
                            <td>EMI:</td>
                            <td>₹{emi:,.2f}</td>
                        </tr>
                        <tr>
                            <td>Total Amount Payable:</td>
                            <td>₹{emi * loan_application.tenure_months:,.2f}</td>
                        </tr>
                    </table>
                </div>
            </div>
            
            <div class="section">
                <div class="section-title">Customer Information:</div>
                <div class="details">
                    <table>
                        <tr>
                            <td>Name:</td>
                            <td>{customer.name}</td>
                        </tr>
                        <tr>
                            <td>Age:</td>
                            <td>{customer.age} years</td>
                        </tr>
                        <tr>
                            <td>City:</td>
                            <td>{customer.city}</td>
                        </tr>
                        <tr>
                            <td>Credit Score:</td>
                            <td>{customer.credit_score}</td>
                        </tr>
                    </table>
                </div>
            </div>
            
            <div class="section">
                <div class="section-title">Terms & Conditions:</div>
                <ul>
                    <li>This sanction is valid for 30 days from the date of issue.</li>
                    <li>Final disbursement is subject to verification of all documents.</li>
                    <li>Interest rates are subject to change as per market conditions.</li>
                    <li>Please contact our customer service for any queries.</li>
                </ul>
            </div>
            
            <div class="footer">
                <p>This is a system-generated document for prototype purposes.</p>
                <p>Tata Capital Financial Services Limited</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Generate PDF using WeasyPrint
    from weasyprint import HTML
    HTML(string=html_content).write_pdf(filepath)
    
    return str(filepath)

