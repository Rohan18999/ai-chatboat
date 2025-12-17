# Migration to Google Gemini

## Changes Made

### 1. Dependencies Updated
- **Removed**: `langchain-openai`, `openai`
- **Added**: `google-generativeai>=0.3.0`

### 2. Code Updates

#### `backend/agents/worker_agents.py`
- Replaced `ChatOpenAI` with `genai.GenerativeModel('gemini-pro')`
- Removed LangChain prompt templates
- Updated to use Gemini's native API:
  - `llm.generate_content()` instead of LangChain chain
  - Direct prompt string formatting
  - Error handling for API calls

#### `backend/agents/master_agent.py`
- Removed unused OpenAI imports (master agent doesn't use LLM)

### 3. Environment Variables
- Changed from `OPENAI_API_KEY` to `GEMINI_API_KEY`
- API key is set in `.env` file

## Installation

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

## Configuration

The API key is already set in `.env.example`. Copy it to `.env`:

```bash
cp .env.example .env
# Or manually create .env with:
# GEMINI_API_KEY=AIzaSyAVqSybzO2B_rk3yO5WSDP2hCmuHaaRFp0
```

## Gemini-Specific Notes

1. **Model**: Using `gemini-pro` (free tier)
2. **Rate Limits**: Free tier has rate limits (60 requests/minute)
3. **Token Limits**: 
   - Input: 30,720 tokens
   - Output: 2,048 tokens (set max_output_tokens=200 for responses)
4. **Temperature**: Set to 0.7 for balanced creativity/consistency

## Differences from OpenAI

1. **No LangChain Integration**: Using native Gemini SDK for simplicity
2. **Prompt Format**: Direct string prompts instead of ChatPromptTemplate
3. **Response Format**: `response.text` instead of `response.content`
4. **Error Handling**: Added try-catch blocks for API failures

## Testing

After installation, restart the server:

```bash
uvicorn main:app --reload --port 8000
```

The agents should now use Gemini instead of OpenAI.

