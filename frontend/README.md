# Loan Sales Chatbot - Frontend

Modern Next.js 14 frontend for the loan sales chatbot.

## Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── api/               # API routes (mock endpoints)
│   ├── layout.tsx         # Root layout
│   ├── page.tsx           # Main page
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── ui/                # shadcn/ui components
│   ├── ChatWindow.tsx     # Main chat interface
│   ├── MessageBubble.tsx  # Message display
│   ├── Sidebar.tsx        # Loan journey sidebar
│   └── FileUploader.tsx   # File upload component
├── lib/                   # Utilities and types
│   ├── types.ts           # TypeScript types
│   └── utils.ts           # Helper functions
└── public/                # Static assets
```

## Features

- Modern ChatGPT-style chat interface
- Responsive design (mobile + desktop)
- File upload support (PDF salary slips)
- Loan journey tracking sidebar
- Smooth animations with Framer Motion
- Beautiful UI with shadcn/ui components

## Backend Integration

Update API endpoints in:
- `app/page.tsx` - Main chat handler
- `app/api/sendMessage/route.ts` - Chat API route
- `app/api/uploadSalarySlip/route.ts` - Upload API route

Change from `/api/...` to `http://localhost:8000/...` when connecting to FastAPI backend.

