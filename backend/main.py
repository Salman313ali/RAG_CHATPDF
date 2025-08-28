from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import uuid
from typing import List, Dict, Any
import chromadb
from pdf_processor import PDFProcessor
from room_manager import RoomManager
from rag_pipeline import RAGPipeline

app = FastAPI(title="ChatRoomAI Backend", version="1.0.0")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
chroma_client = chromadb.PersistentClient(path="./chroma_db")
pdf_processor = PDFProcessor(chroma_client)
room_manager = RoomManager()
rag_pipeline = RAGPipeline()

# Store progress for each upload
upload_progress = {}

async def process_default_pdf(pdf_path: str):
    """Process default PDF and create default room"""
    try:
        print("🔄 Processing default PDF...")
        result = pdf_processor.process_pdf(pdf_path, "default", "default_document.pdf")
        
        if result["success"]:
            # Create default room
            room_id = "default"
            room_name = "Default Document"
            room_manager.create_room(room_id, room_name, "default")
            print(f"✅ Default room created: {room_name}")
            print(f"📊 Processing Summary:")
            print(f"   - Pages: {result['total_pages']}")
            print(f"   - Chunks: {result['total_chunks']}")
            print(f"   - Characters: {result['total_characters']}")
        else:
            print(f"❌ Failed to process default PDF: {result['error']}")
            
    except Exception as e:
        print(f"❌ Error processing default PDF: {e}")

@app.on_event("startup")
async def startup_event():
    """Initialize default PDF processing on first run"""
    try:
        if not room_manager.get_room("default"):
            default_pdf_path = "default2.pdf"
            if os.path.exists(default_pdf_path):
                await process_default_pdf(default_pdf_path)
            else:
                print("Default PDF not found. Please add a default document.")
    except Exception as e:
        print(f"Error during startup: {e}")

async def generate_room_name(content_summary: str) -> str:
    """Generate a meaningful room name using content analysis"""
    try:
        # Simple heuristic-based room name generation
        content_lower = content_summary.lower()
        
        if any(word in content_lower for word in ["law", "legal", "attorney", "court", "judge"]):
            return "Legal & Law Practice"
        elif any(word in content_lower for word in ["medical", "health", "doctor", "patient", "treatment"]):
            return "Healthcare & Medicine"
        elif any(word in content_lower for word in ["technology", "tech", "software", "computer", "digital"]):
            return "Technology & Innovation"
        elif any(word in content_lower for word in ["business", "finance", "market", "company", "management"]):
            return "Business & Finance"
        elif any(word in content_lower for word in ["education", "academic", "research", "study", "learning"]):
            return "Education & Research"
        elif any(word in content_lower for word in ["science", "physics", "chemistry", "biology"]):
            return "Science & Research"
        elif any(word in content_lower for word in ["history", "historical", "past", "ancient"]):
            return "History & Culture"
        elif any(word in content_lower for word in ["art", "creative", "design", "culture"]):
            return "Arts & Culture"
        else:
            return "Professional Document"
            
    except Exception as e:
        print(f"Error generating room name: {e}")
        return "Professional Document"

@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile = File(...), room_name: str = None):
    """Upload PDF and create new chat room"""
    try:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
        # Generate unique room ID
        room_id = str(uuid.uuid4())
        
        # Save uploaded file temporarily
        temp_path = f"temp_{room_id}.pdf"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        print(f"🔄 Starting PDF upload for room: {room_name or 'Auto-generated'}")
        print(f"📁 File: {file.filename}")
        print(f"🆔 Room ID: {room_id}")
        
        # Initialize progress tracking
        upload_progress[room_id] = {
            "stage": "uploading",
            "message": "Starting PDF processing...",
            "progress": 10
        }
        
        # Progress callback function
        def update_progress(stage: str, message: str, progress: int):
            upload_progress[room_id] = {
                "stage": stage,
                "message": message,
                "progress": progress
            }
            print(f"📊 Progress: {stage} - {message} ({progress}%)")
        
        # Process PDF with progress tracking
        collection_name = f"room_{room_id}"
        result = pdf_processor.process_pdf(temp_path, collection_name, file.filename, update_progress)
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        if result["success"]:
            # Generate room name if not provided
            if not room_name:
                # Create a simple content summary for name generation
                content_summary = f"Document with {result['total_pages']} pages, {result['total_chunks']} chunks, {result['total_characters']} characters"
                room_name = await generate_room_name(content_summary)
            
            # Create room
            room_manager.create_room(room_id, room_name, collection_name)
            
            print(f"✅ Room '{room_name}' created successfully!")
            print(f"📊 Final Summary:")
            print(f"   - Room ID: {room_id}")
            print(f"   - Collection: {collection_name}")
            print(f"   - Pages: {result['total_pages']}")
            print(f"   - Chunks: {result['total_chunks']}")
            print(f"   - Characters: {result['total_characters']}")
            
            # Update final progress
            upload_progress[room_id] = {
                "stage": "complete",
                "message": "PDF processed successfully!",
                "progress": 100,
                "details": {
                    "pages": result["total_pages"],
                    "chunks": result["total_chunks"],
                    "characters": result["total_characters"]
                }
            }
            
            return {
                "success": True,
                "room_id": room_id,
                "room_name": room_name,
                "message": result["message"],
                "stats": {
                    "total_pages": result["total_pages"],
                    "total_chunks": result["total_chunks"],
                    "total_characters": result["total_characters"]
                }
            }
        else:
            # Update error progress
            upload_progress[room_id] = {
                "stage": "error",
                "message": f"Error: {result['error']}",
                "progress": 0
            }
            raise HTTPException(status_code=500, detail=result["error"])
            
    except Exception as e:
        print(f"❌ Error in upload_pdf: {e}")
        if room_id in upload_progress:
            upload_progress[room_id] = {
                "stage": "error",
                "message": f"Error: {str(e)}",
                "progress": 0
            }
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/upload_progress/{room_id}")
async def get_upload_progress(room_id: str):
    """Get real-time upload progress"""
    if room_id in upload_progress:
        return upload_progress[room_id]
    else:
        raise HTTPException(status_code=404, detail="Upload not found")

@app.post("/chat/{room_id}")
async def chat(room_id: str, message: Dict[str, str]):
    """Chat with the RAG system"""
    try:
        room = room_manager.get_room(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        
        query = message.get("message", "")
        if not query:
            raise HTTPException(status_code=400, detail="Message is required")
        
        print(f"💬 Chat request in room: {room['name']} (ID: {room_id})")
        print(f"❓ Query: {query[:100]}{'...' if len(query) > 100 else ''}")
        
        # Get collection
        collection = chroma_client.get_collection(name=room["collection_id"])
        
        # Run RAG pipeline
        response, sources = rag_pipeline.run(query, collection)
        
        print(f"🤖 Response generated ({len(response)} chars)")
        if sources:
            print(f"📚 Sources: {', '.join(sources)}")
        
        return {
            "response": response,
            "sources": sources
        }
        
    except Exception as e:
        print(f"❌ Error in chat: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": f"Error processing request: {str(e)}"}
        )

@app.get("/rooms")
async def get_rooms():
    """Get all chat rooms"""
    try:
        rooms = room_manager.get_all_rooms()
        print(f"📋 Retrieved {len(rooms)} rooms")
        return {"rooms": rooms}
    except Exception as e:
        print(f"❌ Error getting rooms: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/delete_room/{room_id}")
async def delete_room(room_id: str):
    """Delete a chat room and its collection"""
    try:
        room = room_manager.get_room(room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Room not found")
        
        print(f"🗑️ Deleting room: {room['name']} (ID: {room_id})")
        
        # Delete ChromaDB collection
        try:
            chroma_client.delete_collection(name=room["collection_id"])
            print(f"🗄️ Deleted collection: {room['collection_id']}")
        except Exception as e:
            print(f"⚠️ Warning: Could not delete collection: {e}")
        
        # Delete room from manager
        room_manager.delete_room(room_id)
        print(f"✅ Room deleted successfully")
        
        return {"success": True, "message": "Room deleted successfully"}
        
    except Exception as e:
        print(f"❌ Error deleting room: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting ChatRoomAI Backend...")
    print("📚 RAG Chatbot with PDF Processing")
    print("🔧 Features: Progress tracking, detailed logging")
    uvicorn.run(app, host="0.0.0.0", port=8000)
