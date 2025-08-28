import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import { Room, Message } from './types';

const App: React.FC = () => {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [currentRoom, setCurrentRoom] = useState<Room | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchRooms();
  }, []);

  const fetchRooms = async () => {
    try {
      const response = await fetch('http://localhost:8000/rooms');
      if (response.ok) {
        const data = await response.json();
        const roomsData = data.rooms || [];
        setRooms(roomsData);
        
        // Set first room as current if no room is selected
        if (roomsData.length > 0 && !currentRoom) {
          setCurrentRoom(roomsData[0]);
        }
      }
    } catch (error) {
      console.error('Error fetching rooms:', error);
    }
  };

  const handleRoomSwitch = (room: Room) => {
    setCurrentRoom(room);
    setMessages([]); // Clear messages when switching rooms
  };

  const handleRoomDelete = async (roomId: string) => {
    try {
      const response = await fetch(`http://localhost:8000/delete_room/${roomId}`, {
        method: 'DELETE',
      });
      
      if (response.ok) {
        // Remove room from state
        setRooms(rooms.filter(room => room.room_id !== roomId));
        
        // If deleted room was current, switch to first available room
        if (currentRoom?.room_id === roomId) {
          const remainingRooms = rooms.filter(room => room.room_id !== roomId);
          if (remainingRooms.length > 0) {
            setCurrentRoom(remainingRooms[0]);
          } else {
            setCurrentRoom(null);
          }
        }
        
        setMessages([]);
      }
    } catch (error) {
      console.error('Error deleting room:', error);
    }
  };

  const handleNewRoom = (newRoom: Room) => {
    setRooms([...rooms, newRoom]);
    setCurrentRoom(newRoom);
    setMessages([]);
  };

  const handleNewMessage = (message: Message) => {
    setMessages(prev => [...prev, message]);
  };

  return (
    <div className="flex h-screen bg-background">
      <Sidebar
        rooms={rooms}
        currentRoom={currentRoom}
        onRoomSwitch={handleRoomSwitch}
        onRoomDelete={handleRoomDelete}
        onNewRoom={handleNewRoom}
      />
      <ChatWindow
        currentRoom={currentRoom}
        messages={messages}
        onNewMessage={handleNewMessage}
        loading={loading}
        setLoading={setLoading}
      />
    </div>
  );
};

export default App;

