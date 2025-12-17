# Dependency Conflict Fix

## Problem

The original `requirements.txt` had a dependency conflict:
- `langchain==0.1.6` requires `langsmith<0.1`
- `langchain-community` (dependency of langchain) requires `langsmith>=0.1.0`

These requirements are incompatible.

## Solution

Updated `requirements.txt` to use:
- `langchain>=0.2.0` (newer version that's compatible)
- `langchain-openai>=0.1.0` (updated to match)
- Other packages use `>=` instead of `==` for more flexibility

## Installation

After updating requirements.txt:

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

If you still encounter issues, try:

```bash
# Clear pip cache
pip cache purge

# Upgrade pip first
pip install --upgrade pip

# Then install requirements
pip install -r requirements.txt
```

## Alternative: Use Latest Compatible Versions

If the above doesn't work, you can let pip resolve dependencies automatically:

```bash
pip install fastapi uvicorn[standard] python-multipart langgraph langchain langchain-openai openai pydantic weasyprint python-dotenv
```

This will install the latest compatible versions.

