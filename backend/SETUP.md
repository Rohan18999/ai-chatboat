# Backend Setup Guide

## Quick Start

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your_key_here" > .env
   # Or manually create .env and add: OPENAI_API_KEY=sk-...
   ```

5. **Create required directories:**
   ```bash
   mkdir -p uploads sanction_letters
   ```

6. **Run the server:**
   ```bash
   uvicorn main:app --reload --port 8000
   # Or use the script:
   chmod +x run.sh
   ./run.sh
   ```

7. **Test the API:**
   - API docs: http://localhost:8000/docs
   - Health check: http://localhost:8000/

## Project Structure

```
backend/
├── main.py                    # FastAPI application entry point
├── requirements.txt          # Python dependencies
├── run.sh                    # Startup script
│
├── agents/
│   ├── __init__.py
│   ├── master_agent.py       # LangGraph orchestration workflow
│   ├── worker_agents.py      # Individual agent implementations
│   └── state.py              # Agent state management
│
├── models/
│   ├── __init__.py
│   ├── schemas.py            # Pydantic data models
│   └── mock_data.py          # Mock customer database
│
└── services/
    ├── __init__.py
    ├── underwriting.py       # Business logic for loan approval
    └── pdf_generator.py      # PDF sanction letter generation
```

## Key Components

### 1. Agent Workflow (LangGraph)
- **Master Agent**: Routes messages to appropriate worker agents
- **Sales Agent**: Collects loan amount and tenure
- **Verification Agent**: Returns mock KYC verification
- **Underwriting Agent**: Applies business rules for approval/rejection
- **Sanction Agent**: Generates PDF sanction letter

### 2. Underwriting Rules
- Credit score < 700 → Reject
- Loan ≤ pre-approved limit → Approve
- Loan ≤ 2× pre-approved limit → Request salary slip
  - If EMI ≤ 50% salary → Approve
  - Else → Reject
- Loan > 2× pre-approved limit → Reject

### 3. API Endpoints
- `POST /chat` - Main chat interface
- `POST /upload-salary-slip` - Upload salary slip PDF
- `GET /download-sanction` - Download sanction letter
- `GET /session/{id}/status` - Get session status

## Testing

Test with curl or Postman:

```bash
# Health check
curl http://localhost:8000/

# Send a chat message
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I need a loan of 5 lakhs for 36 months",
    "customer_name": "Rajesh Kumar"
  }'
```

## Troubleshooting

1. **Import errors**: Make sure you're running from the `backend/` directory
2. **OpenAI API errors**: Check your API key in `.env`
3. **WeasyPrint errors**: On Linux, may need: `sudo apt-get install python3-cffi python3-brotli libpango-1.0-0 libpangoft2-1.0-0`
4. **Port already in use**: Change port in `uvicorn` command or kill existing process

## Next Steps

After backend is running, integrate with the Next.js frontend by updating the API endpoints in the frontend code.

