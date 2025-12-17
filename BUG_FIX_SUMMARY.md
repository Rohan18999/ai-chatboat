# Bug Fix: Salary Slip Upload Flow

## Root Cause

The frontend was using **mock Next.js API routes** instead of the actual FastAPI backend, causing the agent workflow to never trigger after salary slip upload.

### Issues Identified:

1. **Frontend called wrong endpoint**: `/api/uploadSalarySlip` (Next.js mock) instead of `http://localhost:8000/upload-salary-slip` (FastAPI)
2. **No session management**: Frontend didn't track session IDs needed for backend state
3. **No automatic flow continuation**: After upload, the flow stopped waiting for user input instead of automatically triggering underwriting
4. **Missing logging**: No visibility into what was happening at each step

## Changes Made

### Frontend (`frontend/app/page.tsx`)

1. **Added session management**:
   - Track `sessionId` state
   - Store session ID from backend responses
   - Pass session ID to all backend calls

2. **Updated API endpoints**:
   - Changed from `/api/sendMessage` to `${BACKEND_URL}/chat`
   - Changed from `/api/uploadSalarySlip` to `${BACKEND_URL}/upload-salary-slip`
   - Added `BACKEND_URL` constant (defaults to `http://localhost:8000`)

3. **Enhanced upload handler**:
   - Validates session exists before upload
   - Calls backend upload endpoint with session ID
   - Automatically displays agent response from backend
   - Updates journey steps based on status
   - Handles approved/rejected cases

4. **Added journey step updates**:
   - `updateJourneySteps()` function updates sidebar based on agent and status
   - Visual feedback as flow progresses

5. **Added comprehensive logging**:
   - `[Chat]` prefix for chat-related logs
   - `[Upload]` prefix for upload-related logs
   - Logs session IDs, messages, responses, and errors

### Backend (`backend/main.py`)

1. **Enhanced upload endpoint**:
   - Added detailed logging at each step
   - Automatically triggers underwriting agent after upload
   - If approved, automatically triggers sanction agent
   - Returns `agent_response` in response so frontend can display it
   - Returns `sanction_letter_path` if generated

2. **Enhanced chat endpoint**:
   - Added comprehensive logging
   - Logs current agent, next agent, status, and responses
   - Better error handling with stack traces

### Backend (`backend/agents/worker_agents.py`)

1. **Enhanced underwriting agent**:
   - Added detailed logging for decision-making process
   - Logs customer details, loan amount, salary slip status
   - Logs underwriting result (approved/rejected/needs salary slip)
   - Logs next agent routing decisions

## Flow After Fix

1. **User uploads salary slip**:
   - Frontend calls `POST /upload-salary-slip?session_id=xxx`
   - Backend saves file and sets `salary_slip_uploaded = True`
   - Backend automatically triggers underwriting agent

2. **Underwriting runs automatically**:
   - Underwriting agent evaluates loan with salary slip
   - Makes approval/rejection decision
   - Sets next agent (sanction if approved, end if rejected)

3. **If approved**:
   - Backend automatically triggers sanction agent
   - Sanction letter PDF is generated
   - Response includes agent message and sanction letter path

4. **Frontend displays result**:
   - Shows agent response message
   - Updates journey steps in sidebar
   - If approved, shows sanction letter ready message

## Testing

To test the fix:

1. **Start backend**: `cd backend && uvicorn main:app --reload --port 8000`
2. **Start frontend**: `cd frontend && npm run dev`
3. **Test flow**:
   - Send a message to start conversation (creates session)
   - Provide loan amount and tenure
   - When asked for salary slip, upload a PDF
   - Verify underwriting runs automatically
   - Verify approval/rejection message appears
   - If approved, verify sanction letter message appears

## Logs to Watch

### Backend Console:
```
[Upload] Received salary slip upload for session: <session_id>
[Upload] File saved to: <path>
[Upload] Salary slip uploaded flag set to True
[Upload] Triggering underwriting agent with salary slip...
[Underwriting] Starting underwriting agent
[Underwriting] Result - Approved: True/False
[Upload] Underwriting completed. Approved: True/False
[Upload] Next agent: sanction/None
```

### Frontend Console:
```
[Upload] Starting salary slip upload, Session: <session_id>
[Upload] Upload successful: <data>
[Chat] Sending message: <message>
[Chat] Received response: <response>
```

## Environment Variable

Add to `frontend/.env.local` (optional):
```
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

If not set, defaults to `http://localhost:8000`.

