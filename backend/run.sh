#!/bin/bash
# Quick startup script for the backend

echo "Starting Loan Chatbot Backend..."
echo "Make sure you have:"
echo "1. Created virtual environment (python -m venv venv)"
echo "2. Activated it (source venv/bin/activate)"
echo "3. Installed dependencies (pip install -r requirements.txt)"
echo "4. Set OPENAI_API_KEY in .env file"
echo ""
echo "Starting server on http://localhost:8000"
echo "API docs available at http://localhost:8000/docs"
echo ""

uvicorn main:app --reload --port 8000

