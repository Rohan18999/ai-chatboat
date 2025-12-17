# Quick Start Guide

## First Time Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR on Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variable
echo "OPENAI_API_KEY=your_key_here" > .env
# Or manually create .env file and add: OPENAI_API_KEY=sk-...

# Create required directories
mkdir -p uploads sanction_letters

# Run the server
uvicorn main:app --reload --port 8000
```

## Subsequent Runs

```bash
cd backend
source venv/bin/activate  # Activate virtual environment
uvicorn main:app --reload --port 8000
```

## Troubleshooting

### "command not found: uvicorn"
- **Solution**: Make sure you've activated the virtual environment with `source venv/bin/activate`
- You should see `(venv)` in your terminal prompt when activated

### "No module named 'fastapi'"
- **Solution**: Install dependencies with `pip install -r requirements.txt`

### "OPENAI_API_KEY not found"
- **Solution**: Create `.env` file in backend directory with: `OPENAI_API_KEY=sk-your-key-here`

### Port 8000 already in use
- **Solution**: Change port: `uvicorn main:app --reload --port 8001`

