# Loan Sales Chatbot

A modern, AI-powered loan sales chatbot with document verification and loan processing capabilities. This full-stack application features a responsive frontend and a Python FastAPI backend with document processing and AI agent orchestration.

## Features

### Frontend

- 🎨 Modern ChatGPT-style chat interface
- 📱 Fully responsive design (mobile + desktop)
- 📄 File upload support (PDF salary slips)
- 🎯 Loan journey tracking sidebar
- ⚡ Smooth animations with Framer Motion
- 🎨 Beautiful UI with shadcn/ui components
- 🔄 Loading states and error handling

### Backend

- 🚀 FastAPI for high-performance API endpoints
- 🔍 Document processing and verification
- 🤖 AI agent orchestration for loan processing
- 🔒 Secure file handling and storage
- 📊 Data validation and type safety with Pydantic
- 🛡️ CORS and security middleware

## Tech Stack

### Frontend

- **Next.js 14** (App Router)
- **TypeScript**
- **Tailwind CSS**
- **Framer Motion** (animations)
- **shadcn/ui** (UI components)
- **Lucide React** (icons)

### Backend

- **Python 3.11+**
- **FastAPI** (API framework)
- **LangChain** (LLM orchestration)
- **Pydantic** (data validation)
- **Poetry** (dependency management)
- **Pinecone** (vector database)
- **OpenAI** (LLM integration)

## Getting Started

### Prerequisites

- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)
- npm or yarn
- Poetry (Python package manager)

### Frontend Setup

1. Navigate to the frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. Run the development server:

```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

### Backend Setup

1. Navigate to the backend directory:

```bash
cd backend
```

2. Install Poetry (if not already installed):

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. Install dependencies:

```bash
poetry install
```

4. Set up environment variables:

```bash
cp .env.example .env
# Edit .env with your API keys
```

5. Activate the virtual environment and start the server:

```bash
poetry shell
uvicorn app.main:app --reload
```

The backend will be available at [http://localhost:8000](http://localhost:8000)

## Project Structure

```
loan-hackathon/
├── frontend/                  # Next.js frontend
│   ├── app/                   # App router
│   ├── components/            # React components
│   ├── lib/                   # Utilities and types
│   └── public/                # Static assets
│
├── backend/                   # FastAPI backend
│   ├── app/
│   │   ├── api/              # API routes
│   │   ├── core/             # Core configurations
│   │   ├── models/           # Database models
│   │   ├── schemas/          # Pydantic models
│   │   ├── services/         # Business logic
│   │   └── main.py          # FastAPI application
│   ├── tests/                # Test files
│   └── poetry.lock           # Dependencies
│
└── README.md                 # This file
```

## API Endpoints

### Frontend API Routes

- `POST /api/sendMessage` - Process chat messages
- `POST /api/uploadSalarySlip` - Handle document uploads

### Backend API (FastAPI)

- `POST /chat` - Process chat messages with AI agents
- `POST /documents/upload` - Handle document processing
- `GET /journey/{user_id}` - Get user's loan journey status
- `POST /applications` - Submit loan application

## System Architecture

The application follows a microservices architecture with the following components:

1. **Frontend**: Next.js application serving the chat interface
2. **API Gateway**: FastAPI backend handling requests
3. **AI Agents**: Specialized agents for different loan processing stages
4. **Vector Database**: Pinecone for document similarity search
5. **Document Storage**: Secure storage for uploaded documents

## Environment Variables

### Frontend

```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
# Add other frontend environment variables here
```

### Backend

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/loandb

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_ENVIRONMENT=your_environment
PINECONE_INDEX=loan-documents

# Security
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Deployment

### Frontend

1. Build the application:

```bash
cd frontend
npm run build
```

2. Start the production server:

```bash
npm start
```

### Backend

1. Install production dependencies:

```bash
cd backend
poetry install --no-dev
```

2. Run with Gunicorn (production):

```bash
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Testing

### Frontend Tests

```bash
cd frontend
npm test
```

### Backend Tests

```bash
cd backend
poetry run pytest
```

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please open an issue in the GitHub repository.

## License

Private project for loan hackathon.
