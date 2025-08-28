import React, { useState } from 'react';
import { Room } from '../types';
import PDFUploadModal from './PDFUploadModal';

interface SidebarProps {
  rooms: Room[];
  currentRoom: Room | null;
  onRoomSwitch: (room: Room) => void;
  onRoomDelete: (roomId: string) => void;
  onNewRoom: (room: Room) => void;
}

const Sidebar: React.FC<SidebarProps> = ({
  rooms,
  currentRoom,
  onRoomSwitch,
  onRoomDelete,
  onNewRoom
}) => {
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);

  const handleUploadSuccess = (response: any) => {
    // Convert the new response format to Room format
    const newRoom: Room = {
      room_id: response.room_id,
      name: response.room_name,
      collection_id: response.room_id // Use room_id as collection_id for now
    };
    onNewRoom(newRoom);
  };

  return (
    <div className="w-80 bg-white border-r border-gray-200 flex flex-col">
      {/* Header */}
      <div className="p-6 border-b border-gray-200">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">ChatRoomAI</h1>
        <p className="text-sm text-gray-600">Your PDF-powered chat assistant</p>
      </div>

      {/* Upload Button */}
      <div className="p-4 border-b border-gray-200">
        <button
          onClick={() => setIsUploadModalOpen(true)}
          className="w-full bg-blue-500 text-white py-3 px-4 rounded-lg hover:bg-blue-600 transition-colors flex items-center justify-center space-x-2"
        >
          <span className="text-xl">📄</span>
          <span>Upload New PDF</span>
        </button>
      </div>

      {/* Rooms List */}
      <div className="flex-1 overflow-y-auto">
        <div className="p-4">
          <h2 className="text-sm font-semibold text-gray-700 mb-3">Chat Rooms</h2>
          {rooms.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <div className="text-4xl mb-2">📚</div>
              <p>No chat rooms yet</p>
              <p className="text-sm">Upload a PDF to get started</p>
            </div>
          ) : (
            <div className="space-y-2">
              {rooms.map((room) => (
                <div
                  key={room.room_id}
                  className={`p-3 rounded-lg cursor-pointer transition-colors ${
                    currentRoom?.room_id === room.room_id
                      ? 'bg-blue-100 border border-blue-300'
                      : 'hover:bg-gray-50'
                  }`}
                  onClick={() => onRoomSwitch(room)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-medium text-gray-900 truncate">
                        {room.name}
                      </h3>
                      <p className="text-sm text-gray-500 truncate">
                        Room ID: {room.room_id.slice(0, 8)}...
                      </p>
                    </div>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onRoomDelete(room.room_id);
                      }}
                      className="ml-2 p-1 text-gray-400 hover:text-red-500 transition-colors"
                      title="Delete room"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200">
        <div className="text-xs text-gray-500 text-center">
          <p>Powered by LangChain & ChromaDB</p>
          <p>Built with FastAPI & React</p>
        </div>
      </div>

      {/* Upload Modal */}
      <PDFUploadModal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        onUploadSuccess={handleUploadSuccess}
      />
    </div>
  );
};

export default Sidebar;
