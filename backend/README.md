# Loan Chatbot Backend

FastAPI backend with LangGraph agent orchestration for the loan sales chatbot prototype.

## Setup

1. **Create virtual environment:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-your-key-here
```

4. **Create necessary directories:**
```bash
mkdir -p uploads sanction_letters
```

## Running the Backend

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### `GET /`
Health check and list available customers.

### `POST /chat`
Main chat endpoint.
- **Request:**
  ```json
  {
    "message": "I need a loan of 5 lakhs",
    "session_id": "optional-session-id",
    "customer_name": "Rajesh Kumar"
  }
  ```
- **Response:**
  ```json
  {
    "response": "Agent response text",
    "agent": "sales",
    "status": "pending",
    "needs_salary_slip": false,
    "session_id": "session-uuid"
  }
  ```

### `POST /upload-salary-slip`
Upload salary slip PDF.
- **Form data:**
  - `file`: PDF file
  - `session_id`: Session ID from chat

### `GET /download-sanction?session_id=xxx`
Download generated sanction letter PDF.

### `GET /session/{session_id}/status`
Get current session status.

## Agent Workflow

1. **Master Agent** → Routes to appropriate worker
2. **Sales Agent** → Collects loan amount and tenure
3. **Verification Agent** → Returns mock KYC data
4. **Underwriting Agent** → Applies business rules:
   - Credit score < 700 → Reject
   - Loan ≤ pre-approved limit → Approve
   - Loan ≤ 2× pre-approved limit → Check salary slip
   - Loan > 2× pre-approved limit → Reject
5. **Sanction Agent** → Generates PDF sanction letter

## Mock Customers

Available customers (for demo):
- Rajesh Kumar (default)
- Priya Sharma
- Amit Patel
- Sneha Reddy
- Vikram Singh

## Project Structure

```
backend/
├── main.py                 # FastAPI app
├── agents/
│   ├── master_agent.py    # LangGraph orchestration
│   ├── worker_agents.py   # Sales, Verification, Underwriting, Sanction
│   └── state.py           # Agent state management
├── models/
│   ├── schemas.py         # Pydantic models
│   └── mock_data.py       # Mock customer database
├── services/
│   ├── underwriting.py    # Business logic
│   └── pdf_generator.py   # PDF generation
└── requirements.txt
```

## Notes

- This is a **prototype/demo** - not production-ready
- Session state is stored in-memory (will be lost on restart)
- Uses simple pattern matching for extracting loan details (in production, use NLP/NER)
- PDF generation requires WeasyPrint (may need system dependencies on Linux)

