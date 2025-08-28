import PyPDF2
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import chromadb
import os
from typing import List, Dict, Any
import json

class PDFProcessor:
    def __init__(self, chroma_client: chromadb.Client):
        self.chroma_client = chroma_client
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
    
    def process_pdf(self, pdf_path: str, collection_name: str, original_filename: str = None, progress_callback=None) -> Dict[str, Any]:
        """Process PDF and return processing results with progress info"""
        try:
            print(f"🔄 Starting PDF processing: {pdf_path}")
            
            # Use original filename if provided, otherwise extract from path
            if not original_filename:
                original_filename = os.path.basename(pdf_path).replace('temp_', '')
            
            # Update progress
            if progress_callback:
                progress_callback("reading", "Reading PDF file...", 20)
            
            # Read PDF
            print("📖 Reading PDF file...")
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                print(f"📄 Total pages: {total_pages}")
                
                # Extract text with progress
                text = ""
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    page_text = page.extract_text()
                    text += page_text + "\n"
                    if page_num % 10 == 0:  # Show progress every 10 pages
                        print(f"📖 Processed page {page_num}/{total_pages}")
                        if progress_callback:
                            progress_callback("reading", f"Processed page {page_num}/{total_pages}", 20 + (page_num / total_pages) * 20)
                
                print(f"✅ Text extraction complete: {len(text)} characters")
            
            # Update progress
            if progress_callback:
                progress_callback("chunking", "Splitting text into chunks...", 40)
            
            # Split text into chunks
            print("✂️ Splitting text into chunks...")
            chunks = self.text_splitter.split_text(text)
            print(f"📊 Created {len(chunks)} chunks")
            
            # Create or get collection
            print(f"🗄️ Setting up ChromaDB collection: {collection_name}")
            if progress_callback:
                progress_callback("setup", "Setting up database...", 50)
            
            collection = self.chroma_client.get_or_create_collection(
                name=collection_name,
                metadata={"source": original_filename, "total_chunks": len(chunks)}
            )
            
            # Add chunks to collection with progress
            print("🔗 Adding chunks to vector database...")
            if progress_callback:
                progress_callback("processing", "Adding chunks to database...", 60)
            
            chunk_embeddings = []
            chunk_texts = []
            chunk_metadatas = []
            
            # Calculate approximate page numbers for chunks
            total_chunks = len(chunks)
            for i, chunk in enumerate(chunks):
                # Estimate which page this chunk came from based on position
                # This is an approximation since chunks may span multiple pages
                estimated_page = max(1, min(total_pages, int((i / total_chunks) * total_pages) + 1))
                
                # Create metadata for each chunk
                metadata = {
                    "source": original_filename,
                    "chunk_index": i,
                    "total_chunks": total_chunks,
                    "chunk_size": len(chunk),
                    "estimated_page": estimated_page,
                    "total_pages": total_pages
                }
                
                chunk_texts.append(chunk)
                chunk_metadatas.append(metadata)
                
                # Show progress every 5 chunks or for every chunk if less than 20
                if total_chunks <= 20 or (i + 1) % 5 == 0 or i == total_chunks - 1:
                    print(f"🔗 Added chunk {i + 1}/{total_chunks} (Page ~{estimated_page}, {len(chunk)} chars)")
                    if progress_callback:
                        progress_callback("processing", f"Added chunk {i + 1}/{total_chunks}", 60 + (i / total_chunks) * 20)
            
            # Get embeddings for all chunks at once
            print("🧠 Generating embeddings...")
            if progress_callback:
                progress_callback("embeddings", "Generating AI embeddings...", 80)
            
            chunk_embeddings = self.embeddings.embed_documents(chunk_texts)
            
            # Add to collection
            collection.add(
                ids=[f"chunk_{i}" for i in range(len(chunk_texts))],
                embeddings=chunk_embeddings,
                documents=chunk_texts,
                metadatas=chunk_metadatas
            )
            
            # Final progress update
            if progress_callback:
                progress_callback("complete", "PDF processing complete!", 100)
            
            print(f"✅ Successfully processed {len(chunks)} chunks!")
            
            return {
                "success": True,
                "total_pages": total_pages,
                "total_chunks": len(chunks),
                "total_characters": len(text),
                "collection_name": collection_name,
                "message": f"Successfully processed {len(chunks)} chunks from {total_pages} pages"
            }
            
        except Exception as e:
            error_msg = f"Error processing PDF: {str(e)}"
            print(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
