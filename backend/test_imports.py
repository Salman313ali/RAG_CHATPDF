#!/usr/bin/env python3
"""
Test script to verify all imports work correctly
Run this before starting the main application
"""

print("Testing ChatRoomAI backend imports...")

try:
    print("✓ Importing FastAPI...")
    from fastapi import FastAPI
    
    print("✓ Importing LangChain modules...")
    from langchain.schema import Document
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_groq import ChatGroq
    from langchain.schema.runnable import RunnablePassthrough
    from langchain.schema.output_parser import StrOutputParser
    from langchain.schema.retriever import BaseRetriever
    from langchain.prompts import ChatPromptTemplate
    
    print("✓ Importing ChromaDB...")
    import chromadb
    
    print("✓ Importing PDF processing...")
    import PyPDF2
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    print("✓ Importing utility modules...")
    import os
    import uuid
    import json
    from typing import List, Dict, Any
    from pydantic import BaseModel
    
    print("\n🎉 All imports successful! Backend is ready to run.")
    print("\nNext steps:")
    print("1. Set your GROQ_API_KEY in .env file")
    print("2. Place a default PDF at: default_document.pdf")
    print("3. Run: python main.py")
    
except ImportError as e:
    print(f"\n❌ Import error: {e}")
    print("\nPlease install missing dependencies:")
    print("pip install -r requirements.txt")
    
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    print(f"Error type: {type(e).__name__}")
