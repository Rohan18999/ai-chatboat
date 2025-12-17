# Environment Setup

## Error: Gemini API Key Not Found

If you see this error:
```
ValueError: GEMINI_API_KEY environment variable is not set
```

## Solution

1. **The API key is already configured in `.env.example`**

2. **Set up the .env file:**
   ```bash
   cd backend
   # Copy from example (already has the key):
   cp .env.example .env
   # Or manually create .env with:
   echo "GEMINI_API_KEY=AIzaSyAVqSybzO2B_rk3yO5WSDP2hCmuHaaRFp0" > .env
   ```

3. **Verify the .env file:**
   ```bash
   cat .env
   # Should show: GEMINI_API_KEY=AIzaSy...
   ```

4. **Restart the server:**
   ```bash
   # Stop the current server (Ctrl+C)
   # Then restart:
   uvicorn main:app --reload --port 8000
   ```

## Important Notes

- The `.env` file is in `.gitignore` - it won't be committed to git
- Never share your API key publicly
- Using Google Gemini (free tier) - rate limits apply (60 requests/minute)

## Alternative: Set Environment Variable Directly

If you prefer not to use .env file:

```bash
export GEMINI_API_KEY=AIzaSyAVqSybzO2B_rk3yO5WSDP2hCmuHaaRFp0
uvicorn main:app --reload --port 8000
```

