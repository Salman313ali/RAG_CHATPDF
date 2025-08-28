# ChatRoomAI 🚀

A complete RAG (Retrieval Augmented Generation) chatbot system built with **LangChain Runnables**, **FastAPI backend**, and **React.js frontend**. ChatRoomAI allows users to upload PDF documents and have intelligent conversations about their content using advanced AI capabilities.

## ✨ Features

### 🎯 Core Functionality
- **PDF Processing**: Upload and process PDF documents with automatic text chunking
- **Chat Rooms**: Create dedicated chat rooms for each uploaded PDF
- **RAG Pipeline**: Advanced retrieval-augmented generation using LangChain Runnables
- **Vector Storage**: ChromaDB integration for efficient document retrieval
- **AI Chat**: Groq LLM integration for intelligent responses

### 🔧 Technical Features
- **LangChain Runnables**: Modern, composable AI pipeline architecture
- **HuggingFace Embeddings**: `sentence-transformers/all-mpnet-base-v2` for semantic search
- **ChromaDB**: Vector database with separate collections per chat room
- **FastAPI**: High-performance Python backend with automatic API documentation
- **React.js**: Modern, responsive frontend with TypeScript
- **TailwindCSS**: Beautiful, customizable UI with smooth animations

### 🎨 Design & UX
- **Modern UI**: Clean, professional interface with smooth transitions
- **Responsive Design**: Works seamlessly on desktop and mobile devices
- **Real-time Chat**: Live message updates with loading indicators
- **Drag & Drop**: Intuitive PDF upload with visual feedback
- **Room Management**: Easy switching between chat rooms

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Groq API key ([Get one here](https://console.groq.com/))

### 1. Clone the Repository
```bash
git clone <repository-url>
cd RAG_CHAT_APP
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp env_example.txt .env
# Edit .env and add your GROQ_API_KEY

# Run the backend
python main.py
```

The backend will start on `http://localhost:8000`

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The frontend will start on `http://localhost:3000`

## 📁 Project Structure

```
RAG_CHAT_APP/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── rag_pipeline.py      # LangChain RAG pipeline
│   ├── pdf_processor.py     # PDF processing & ChromaDB
│   ├── room_manager.py      # Chat room management
│   ├── requirements.txt     # Python dependencies
│   └── env_example.txt      # Environment variables template
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── types.ts         # TypeScript definitions
│   │   ├── App.tsx          # Main application
│   │   └── index.tsx        # Entry point
│   ├── public/              # Static assets
│   ├── package.json         # Node.js dependencies
│   └── tailwind.config.js   # TailwindCSS configuration
└── README.md
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the backend directory:

```env
# Required: Get from https://console.groq.com/
GROQ_API_KEY=your_groq_api_key_here

# Optional: Customize paths and settings
CHROMA_DB_PATH=./chroma_db
HOST=0.0.0.0
PORT=8000
```

### Default PDF Document
The system automatically processes a default PDF on first run. Place a PDF document (200+ pages recommended) at:
```
backend/default_document.pdf
```

## 🎯 Usage

### 1. First Run
- Start the backend and frontend
- The system automatically processes the default PDF
- A "Default Document" chat room is created

### 2. Upload New PDFs
- Click "Upload PDF" in the sidebar
- Enter a room name
- Drag & drop or select a PDF file
- A new chat room is created automatically

### 3. Chat with Documents
- Select a chat room from the sidebar
- Ask questions about the uploaded document
- The AI responds using only the document content
- Sources are displayed for transparency

### 4. Manage Chat Rooms
- Switch between rooms using the sidebar
- Delete rooms (removes associated ChromaDB collections)
- Each room maintains its own conversation history

## 🔍 RAG Pipeline

The system uses a sophisticated RAG pipeline:

1. **Document Processing**: PDF → Text chunks with metadata
2. **Embedding Generation**: HuggingFace `all-mpnet-base-v2` embeddings
3. **Vector Storage**: ChromaDB collections per chat room
4. **Semantic Search**: Top-k retrieval (k=5) based on query similarity
5. **LLM Generation**: Groq LLM with strict context adherence
6. **Response Validation**: Ensures responses are grounded in retrieved content

### Anti-Hallucination Measures
- Strict system prompt: "Only use retrieved context to answer"
- Fallback response: "I could not find it" when no relevant content exists
- Source attribution for all responses

## 🎨 Customization

### Colors & Styling
The UI uses a carefully crafted color palette:
- **Primary**: `#3399FF` - Modern, tech-oriented feel
- **Background**: `#F2F8FF` - Clean, calming backdrop
- **Accent**: `#6666FF` - Interactive elements

### Fonts
- **Headlines**: Space Grotesk (modern, tech-focused)
- **Body**: Inter (highly readable)

### Animations
- Smooth transitions for messages
- Loading indicators during AI processing
- Hover effects and micro-interactions

## 🚀 Deployment

### Backend Deployment
```bash
# Production server
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Frontend Deployment
```bash
npm run build
# Deploy the build/ folder to your hosting service
```

## 🔒 Security Considerations

- CORS configured for development (localhost:3000)
- File upload validation (PDF only)
- Temporary file cleanup after processing
- No sensitive data stored in plain text

## 🐛 Troubleshooting

### Common Issues

1. **ChromaDB Connection Error**
   - Ensure write permissions in the project directory
   - Check if ChromaDB is properly installed

2. **Groq API Errors**
   - Verify your API key is correct
   - Check API quota and rate limits

3. **PDF Processing Issues**
   - Ensure PDF is not password-protected
   - Check file size (recommended: <50MB)
   - Verify PDF contains extractable text

4. **Frontend Connection Issues**
   - Ensure backend is running on port 8000
   - Check CORS configuration
   - Verify network connectivity

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **LangChain**: For the excellent RAG framework
- **Groq**: For fast, reliable LLM inference
- **HuggingFace**: For high-quality embedding models
- **ChromaDB**: For efficient vector storage
- **FastAPI**: For the modern Python web framework

## 📞 Support

For questions, issues, or contributions:
- Open an issue on GitHub
- Check the documentation
- Review the troubleshooting section

---

**Built with ❤️ using modern AI technologies**

