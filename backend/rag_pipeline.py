from langchain.schema import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain.schema.output_parser import StrOutputParser
from langchain.prompts import ChatPromptTemplate
import os
from typing import List, Tuple, Any
import chromadb
from dotenv import load_dotenv

load_dotenv()

def retrieve_documents(query: str, collection: chromadb.Collection, k: int = 8) -> List[Document]:
    """Retrieve relevant documents from ChromaDB with improved search"""
    try:
        # Get embeddings for the query
        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )
        query_embedding = embeddings.embed_query(query)
        
        # Search in ChromaDB with better parameters
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Filter results by distance threshold for better relevance
        documents = []
        if results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                # Check if distance is reasonable (lower is better)
                distance = results['distances'][0][i] if results['distances'] and results['distances'][0] else float('inf')
                
                # Only include documents with reasonable similarity (distance < 1.5 is typically good)
                if distance < 1.5:
                    metadata = {}
                    if results['metadatas'] and results['metadatas'][0]:
                        metadata = results['metadatas'][0][i] or {}
                    
                    # Add distance to metadata for debugging
                    metadata['similarity_score'] = 1.0 - min(distance, 1.0)
                    
                    documents.append(Document(
                        page_content=doc,
                        metadata=metadata
                    ))
        
        # Sort by similarity score (best matches first)
        documents.sort(key=lambda x: x.metadata.get('similarity_score', 0), reverse=True)
        
        # If no documents passed the similarity threshold, return the top results anyway
        if not documents and results['documents'] and results['documents'][0]:
            for i, doc in enumerate(results['documents'][0]):
                metadata = {}
                if results['metadatas'] and results['metadatas'][0]:
                    metadata = results['metadatas'][0][i] or {}
                
                documents.append(Document(
                    page_content=doc,
                    metadata=metadata
                ))
        
        return documents
        
    except Exception as e:
        print(f"Error in retrieval: {e}")
        return []

class RAGPipeline:
    """RAG Pipeline using LangChain Runnables"""
    
    def __init__(self):
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2"
        )
        
        # Initialize Groq LLM using ChatGroq
        self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model_name="llama-3.3-70b-versatile"
        )
        
        # Base system prompt
        self.base_system_prompt = """You are an expert AI assistant specialized in analyzing and answering questions based on provided documents. Your role is to provide accurate, helpful, and well-structured answers using ONLY the information found in the given context.

IMPORTANT RULES:
1. ONLY use information from the provided context to answer questions
2. If the context doesn't contain enough information to answer the question completely, say so clearly
3. If no relevant information is found, respond with exactly: "I could not find it."
4. Always cite specific sources when possible (e.g., "According to Page X..." or "From Document 1...")
5. Be precise and factual - don't make assumptions or add information not in the context
6. Structure your answers clearly with proper formatting and bullet points when appropriate
7. If asked for specific details like numbers, dates, or names, only provide what's explicitly stated in the context
8. When multiple documents contain relevant information, synthesize them into a comprehensive answer
9. If there are conflicting pieces of information in the context, acknowledge this and present both sides

CONTEXT:
{context}

QUESTION: {question}

Please provide a comprehensive answer based on the context above. If you need to reference specific parts, mention the relevant document numbers and page numbers. Structure your response clearly and cite your sources."""
        
        # Specialized prompts for different question types
        self.fact_prompt = """You are answering a factual question. Focus on providing:
- Direct, precise answers
- Specific numbers, dates, names, or facts when available
- Clear citations to page numbers
- Concise but complete information

{base_prompt}"""
        
        self.analysis_prompt = """You are answering an analytical question. Focus on providing:
- Comprehensive analysis and explanation
- Multiple perspectives if available in the context
- Clear structure with bullet points or numbered lists
- Synthesis of information from multiple sources
- Critical evaluation of the information

{base_prompt}"""
        
        # Create the base prompt template
        self.base_prompt = ChatPromptTemplate.from_template(self.base_system_prompt)
        
        # Create the prompt template
        # self.prompt is now created dynamically based on question type
    
    def run(self, query: str, collection: chromadb.Collection) -> Tuple[str, List[str]]:
        """Run the RAG pipeline with improved context handling"""
        try:
            # Analyze query type to determine optimal retrieval strategy
            query_lower = query.lower()
            is_fact_question = any(word in query_lower for word in ['what', 'when', 'where', 'who', 'how many', 'how much'])
            is_analysis_question = any(word in query_lower for word in ['explain', 'describe', 'analyze', 'compare', 'discuss'])
            
            # Adjust retrieval based on question type
            if is_fact_question:
                k = 6  # Fewer, more focused results for factual questions
            elif is_analysis_question:
                k = 10  # More results for analysis questions
            else:
                k = 8  # Default for general questions
            
            # Get relevant documents using the improved function
            documents = retrieve_documents(query, collection, k=k)
            
            if not documents:
                return "I could not find it.", []
            
            # Create context from retrieved documents with better formatting
            context_parts = []
            for i, doc in enumerate(documents):
                source_info = ""
                if doc.metadata and 'source' in doc.metadata:
                    source_name = doc.metadata['source']
                    if 'estimated_page' in doc.metadata:
                        source_info = f" (Page {doc.metadata['estimated_page']})"
                    elif 'page' in doc.metadata:
                        source_info = f" (Page {doc.metadata['page']})"
                
                # Add similarity score for debugging
                similarity = doc.metadata.get('similarity_score', 0)
                similarity_text = f" [Relevance: {similarity:.2f}]" if similarity > 0 else ""
                
                context_parts.append(f"--- DOCUMENT {i+1}{source_info}{similarity_text} ---\n{doc.page_content}")
            
            context = "\n\n".join(context_parts)
            
            # Select appropriate prompt based on question type
            if is_fact_question:
                prompt_template = ChatPromptTemplate.from_template(self.fact_prompt.format(base_prompt=self.base_system_prompt))
            elif is_analysis_question:
                prompt_template = ChatPromptTemplate.from_template(self.analysis_prompt.format(base_prompt=self.base_system_prompt))
            else:
                prompt_template = self.base_prompt
            
            # Create the RAG chain for this specific query
            chain = (
                prompt_template
                | self.llm
                | StrOutputParser()
            )
            
            # Run the chain with enhanced parameters
            response = chain.invoke({
                "context": context,
                "question": query
            })
            
            # Post-process response for better formatting
            response = self._enhance_response(response, query, documents)
            
            # Extract sources (page numbers if available)
            sources = []
            for doc in documents:
                if doc.metadata and 'source' in doc.metadata:
                    source_name = doc.metadata['source']
                    page_info = ""
                    if 'estimated_page' in doc.metadata:
                        page_info = f" (Page {doc.metadata['estimated_page']})"
                    elif 'page' in doc.metadata:
                        page_info = f" (Page {doc.metadata['page']})"
                    sources.append(f"{source_name}{page_info}")
                elif doc.metadata and 'page' in doc.metadata:
                    sources.append(f"Page {doc.metadata['page']}")
                else:
                    sources.append("Unknown source")
            
            return response, sources
            
        except Exception as e:
            print(f"Error in RAG pipeline: {e}")
            return f"Error processing request: {str(e)}", []
    
    def _enhance_response(self, response: str, query: str, documents: List[Document]) -> str:
        """Enhance the response with better formatting and structure"""
        try:
            # Add a summary of sources used
            source_summary = []
            for i, doc in enumerate(documents):
                if doc.metadata and 'source' in doc.metadata:
                    source_name = doc.metadata['source']
                    page_info = ""
                    if 'estimated_page' in doc.metadata:
                        page_info = f" (Page {doc.metadata['estimated_page']})"
                    elif 'page' in doc.metadata:
                        page_info = f" (Page {doc.metadata['page']})"
                    
                    similarity = doc.metadata.get('similarity_score', 0)
                    if similarity > 0:
                        source_summary.append(f"• {source_name}{page_info} [Relevance: {similarity:.2f}]")
                    else:
                        source_summary.append(f"• {source_name}{page_info}")
            
            # Add source summary to response if not already present
            if source_summary and "Sources:" not in response:
                response += f"\n\n**Sources Used:**\n" + "\n".join(source_summary)
            
            return response
            
        except Exception as e:
            print(f"Error enhancing response: {e}")
            return response
