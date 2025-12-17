# Project Structure

## Overview

This project is organized into two main directories:
- `/frontend` - Next.js 14 frontend application
- `/backend` - FastAPI backend with LangGraph agents

## Frontend Structure

```
frontend/
├── app/
│   ├── api/                    # Mock API routes (for demo)
│   │   ├── sendMessage/
│   │   └── uploadSalarySlip/
│   ├── globals.css             # Global styles
│   ├── layout.tsx              # Root layout
│   └── page.tsx                # Main page
├── components/
│   ├── ui/                     # shadcn/ui components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   └── input.tsx
│   ├── ChatWindow.tsx          # Main chat interface
│   ├── FileUploader.tsx        # File upload component
│   ├── MessageBubble.tsx       # Message display
│   └── Sidebar.tsx             # Loan journey sidebar
├── lib/
│   ├── types.ts                # TypeScript types
│   └── utils.ts                # Utility functions
├── public/                     # Static assets
├── package.json
├── tsconfig.json
├── tailwind.config.js
├── next.config.js
└── postcss.config.js
```

## Backend Structure

```
backend/
├── main.py                     # FastAPI application
├── requirements.txt
├── agents/
│   ├── master_agent.py        # LangGraph orchestration
│   ├── worker_agents.py       # Individual agents
│   └── state.py               # State management
├── models/
│   ├── schemas.py             # Pydantic models
│   └── mock_data.py           # Mock customer data
└── services/
    ├── underwriting.py        # Business logic
    └── pdf_generator.py       # PDF generation
```

## Running the Project

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Integration

To connect frontend to backend:
1. Update API endpoints in `frontend/app/page.tsx`
2. Change `/api/...` to `http://localhost:8000/...`
3. Or use Next.js API routes as proxy

