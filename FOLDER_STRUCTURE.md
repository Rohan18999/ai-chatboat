# Project Folder Structure

```
loan-hackathon/
├── app/
│   ├── api/
│   │   ├── sendMessage/
│   │   │   └── route.ts          # Mock API for chat messages
│   │   └── uploadSalarySlip/
│   │       └── route.ts          # Mock API for file uploads
│   ├── globals.css               # Global styles & Tailwind directives
│   ├── layout.tsx                # Root layout component
│   └── page.tsx                  # Main page component
│
├── components/
│   ├── ui/                       # shadcn/ui components
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   └── input.tsx
│   ├── ChatWindow.tsx            # Main chat interface
│   ├── FileUploader.tsx          # File upload component
│   ├── MessageBubble.tsx         # Message display component
│   └── Sidebar.tsx               # Loan journey sidebar
│
├── lib/
│   ├── types.ts                  # TypeScript type definitions
│   └── utils.ts                  # Utility functions
│
├── public/
│   └── uploads/                  # Uploaded files (created automatically)
│
├── .gitignore
├── next.config.js                # Next.js configuration
├── package.json                  # Dependencies
├── postcss.config.js             # PostCSS configuration
├── tailwind.config.js            # Tailwind CSS configuration
├── tsconfig.json                 # TypeScript configuration
└── README.md                     # Project documentation
```

## Key Files

### Core Application
- **`app/page.tsx`** - Main page with chat interface and sidebar
- **`app/layout.tsx`** - Root layout with metadata
- **`app/globals.css`** - Global styles and CSS variables

### Components
- **`components/ChatWindow.tsx`** - Main chat container with message list and input
- **`components/MessageBubble.tsx`** - Individual message display with animations
- **`components/Sidebar.tsx`** - Customer info and loan journey tracker
- **`components/FileUploader.tsx`** - Drag-and-drop file upload component

### API Routes (Mock)
- **`app/api/sendMessage/route.ts`** - Handles chat messages (TODO: integrate with Master Agent)
- **`app/api/uploadSalarySlip/route.ts`** - Handles file uploads (TODO: integrate with verification agent)

### Utilities
- **`lib/types.ts`** - TypeScript interfaces for Message, UploadedFile, LoanJourneyStep
- **`lib/utils.ts`** - Helper functions (cn, formatTimestamp, formatFileSize)

