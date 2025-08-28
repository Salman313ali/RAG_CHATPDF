import React, { useState } from 'react';
import { UploadResponse, UploadProgress } from '../types';

interface PDFUploadModalProps {
  isOpen: boolean;
  onClose: () => void;
  onUploadSuccess: (response: UploadResponse) => void;
}

const PDFUploadModal: React.FC<PDFUploadModalProps> = ({ isOpen, onClose, onUploadSuccess }) => {
  const [file, setFile] = useState<File | null>(null);
  const [roomName, setRoomName] = useState('');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<UploadProgress>({
    stage: 'uploading',
    message: '',
    progress: 0
  });

  const handleFileDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && droppedFile.type === 'application/pdf') {
      setFile(droppedFile);
      if (!roomName) {
        setRoomName(droppedFile.name.replace('.pdf', ''));
      }
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile && selectedFile.type === 'application/pdf') {
      setFile(selectedFile);
      if (!roomName) {
        setRoomName(selectedFile.name.replace('.pdf', ''));
      }
    }
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!file || !roomName.trim()) return;

    setIsUploading(true);
    setUploadProgress({
      stage: 'uploading',
      message: 'Starting PDF upload...',
      progress: 10
    });

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('room_name', roomName.trim());

      setUploadProgress({
        stage: 'uploading',
        message: 'Uploading PDF file...',
        progress: 30
      });

      const response = await fetch('http://localhost:8000/upload_pdf', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed: ${response.statusText}`);
      }

      setUploadProgress({
        stage: 'processing',
        message: 'Processing PDF...',
        progress: 60
      });

      const result: UploadResponse = await response.json();

      if (result.success) {
        setUploadProgress({
          stage: 'complete',
          message: 'PDF processed successfully!',
          progress: 100,
          details: {
            pages: result.stats.total_pages,
            chunks: result.stats.total_chunks,
            characters: result.stats.total_characters
          }
        });

        // Wait a moment to show success message
        setTimeout(() => {
          onUploadSuccess(result);
          onClose();
          resetForm();
        }, 1500);
      } else {
        throw new Error(result.message || 'Upload failed');
      }

    } catch (error) {
      console.error('Upload error:', error);
      setUploadProgress({
        stage: 'error',
        message: `Error: ${error instanceof Error ? error.message : 'Upload failed'}`,
        progress: 0
      });
    } finally {
      setIsUploading(false);
    }
  };

  const resetForm = () => {
    setFile(null);
    setRoomName('');
    setUploadProgress({
      stage: 'uploading',
      message: '',
      progress: 0
    });
  };

  const handleClose = () => {
    if (!isUploading) {
      resetForm();
      onClose();
    }
  };

  const getProgressColor = () => {
    switch (uploadProgress.stage) {
      case 'uploading': return 'bg-blue-500';
      case 'processing': return 'bg-yellow-500';
      case 'complete': return 'bg-green-500';
      case 'error': return 'bg-red-500';
      default: return 'bg-blue-500';
    }
  };

  const getStageIcon = () => {
    switch (uploadProgress.stage) {
      case 'uploading': return '📤';
      case 'processing': return '⚙️';
      case 'complete': return '✅';
      case 'error': return '❌';
      default: return '📤';
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 w-full max-w-md mx-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-gray-800">Upload PDF</h2>
          <button
            onClick={handleClose}
            disabled={isUploading}
            className="text-gray-500 hover:text-gray-700 disabled:opacity-50"
          >
            ✕
          </button>
        </div>

        {!isUploading ? (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Room Name
              </label>
              <input
                type="text"
                value={roomName}
                onChange={(e) => setRoomName(e.target.value)}
                placeholder="Enter room name"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                PDF File
              </label>
              <div
                onDrop={handleFileDrop}
                onDragOver={(e) => e.preventDefault()}
                className="border-2 border-dashed border-gray-300 rounded-md p-6 text-center hover:border-blue-400 transition-colors"
              >
                <input
                  type="file"
                  accept=".pdf"
                  onChange={handleFileSelect}
                  className="hidden"
                  id="file-input"
                />
                <label htmlFor="file-input" className="cursor-pointer">
                  {file ? (
                    <div className="text-green-600">
                      <div className="text-2xl mb-2">📄</div>
                      <div className="font-medium">{file.name}</div>
                      <div className="text-sm text-gray-500">
                        {(file.size / 1024 / 1024).toFixed(2)} MB
                      </div>
                    </div>
                  ) : (
                    <div className="text-gray-500">
                      <div className="text-2xl mb-2">📁</div>
                      <div>Drop PDF here or click to select</div>
                      <div className="text-sm">Supports .pdf files</div>
                    </div>
                  )}
                </label>
              </div>
            </div>

            <button
              type="submit"
              disabled={!file || !roomName.trim()}
              className="w-full bg-blue-500 text-white py-2 px-4 rounded-md hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
            >
              Create Chat Room
            </button>
          </form>
        ) : (
          <div className="space-y-4">
            {/* Progress Bar */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-700">
                  {getStageIcon()} {uploadProgress.message}
                </span>
                <span className="text-sm text-gray-500">
                  {uploadProgress.progress}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`h-2 rounded-full transition-all duration-300 ${getProgressColor()}`}
                  style={{ width: `${uploadProgress.progress}%` }}
                />
              </div>
            </div>

            {/* Processing Details */}
            {uploadProgress.details && (
              <div className="bg-gray-50 rounded-md p-3 space-y-2">
                <div className="text-sm font-medium text-gray-700">Processing Summary:</div>
                <div className="grid grid-cols-3 gap-2 text-xs text-gray-600">
                  <div>
                    <span className="font-medium">Pages:</span> {uploadProgress.details.pages}
                  </div>
                  <div>
                    <span className="font-medium">Chunks:</span> {uploadProgress.details.chunks}
                  </div>
                  <div>
                    <span className="font-medium">Chars:</span> {(uploadProgress.details.characters / 1000).toFixed(1)}k
                  </div>
                </div>
              </div>
            )}

            {/* Status Message */}
            <div className="text-center">
              {uploadProgress.stage === 'error' ? (
                <button
                  onClick={resetForm}
                  className="bg-red-500 text-white py-2 px-4 rounded-md hover:bg-red-600 transition-colors"
                >
                  Try Again
                </button>
              ) : (
                <div className="text-sm text-gray-500">
                  {uploadProgress.stage === 'complete' 
                    ? 'Redirecting to new chat room...' 
                    : 'Please wait while we process your PDF...'
                  }
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default PDFUploadModal;

