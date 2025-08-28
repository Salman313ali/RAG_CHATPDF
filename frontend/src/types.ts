

export interface Room {
  room_id: string;
  name: string;
  collection_id: string;
}

export interface Message {
  id: string;
  content: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  sources?: string[];
}

export interface ChatResponse {
  response: string;
  sources: string[];
}

export interface UploadResponse {
  success: boolean;
  room_id: string;
  room_name: string;
  message: string;
  stats: {
    total_pages: number;
    total_chunks: number;
    total_characters: number;
  };
}

export interface UploadProgress {
  stage: 'uploading' | 'reading' | 'chunking' | 'setup' | 'processing' | 'embeddings' | 'complete' | 'error';
  message: string;
  progress: number;
  details?: {
    pages: number;
    chunks: number;
    characters: number;
  };
}
