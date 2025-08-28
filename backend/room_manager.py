import json
import os
from typing import List, Dict, Any, Optional

class RoomManager:
    """Manages chat rooms and their metadata"""
    
    def __init__(self, storage_file: str = "rooms.json"):
        self.storage_file = storage_file
        self.rooms = self._load_rooms()
    
    def _load_rooms(self) -> Dict[str, Dict[str, Any]]:
        """Load rooms from storage file"""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            print(f"Error loading rooms: {e}")
            return {}
    
    def _save_rooms(self):
        """Save rooms to storage file"""
        try:
            with open(self.storage_file, 'w') as f:
                json.dump(self.rooms, f, indent=2)
        except Exception as e:
            print(f"Error saving rooms: {e}")
    
    def create_room(self, room_id: str, name: str, collection_id: str) -> Dict[str, Any]:
        """Create a new chat room"""
        try:
            room = {
                'room_id': room_id,
                'name': name,
                'collection_id': collection_id,
                'created_at': self._get_timestamp(),
                'message_count': 0
            }
            
            self.rooms[room_id] = room
            self._save_rooms()
            
            print(f"Created room: {name} (ID: {room_id})")
            return room
            
        except Exception as e:
            print(f"Error creating room: {e}")
            return {}
    
    def get_room(self, room_id: str) -> Optional[Dict[str, Any]]:
        """Get room by ID"""
        return self.rooms.get(room_id)
    
    def get_all_rooms(self) -> List[Dict[str, Any]]:
        """Get all rooms"""
        return list(self.rooms.values())
    
    def update_room(self, room_id: str, updates: Dict[str, Any]) -> bool:
        """Update room metadata"""
        try:
            if room_id in self.rooms:
                self.rooms[room_id].update(updates)
                self._save_rooms()
                return True
            return False
        except Exception as e:
            print(f"Error updating room: {e}")
            return False
    
    def delete_room(self, room_id: str) -> bool:
        """Delete a room"""
        try:
            if room_id in self.rooms:
                deleted_room = self.rooms.pop(room_id)
                self._save_rooms()
                print(f"Deleted room: {deleted_room['name']} (ID: {room_id})")
                return True
            return False
        except Exception as e:
            print(f"Error deleting room: {e}")
            return False
    
    def increment_message_count(self, room_id: str) -> bool:
        """Increment message count for a room"""
        try:
            if room_id in self.rooms:
                self.rooms[room_id]['message_count'] += 1
                self._save_rooms()
                return True
            return False
        except Exception as e:
            print(f"Error incrementing message count: {e}")
            return False
    
    def get_room_stats(self, room_id: str) -> Optional[Dict[str, Any]]:
        """Get room statistics"""
        room = self.get_room(room_id)
        if room:
            return {
                'name': room['name'],
                'message_count': room['message_count'],
                'created_at': room['created_at']
            }
        return None
    
    def _get_timestamp(self) -> str:
        """Get current timestamp as string"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def search_rooms(self, query: str) -> List[Dict[str, Any]]:
        """Search rooms by name"""
        try:
            query_lower = query.lower()
            matching_rooms = []
            
            for room in self.rooms.values():
                if query_lower in room['name'].lower():
                    matching_rooms.append(room)
            
            return matching_rooms
            
        except Exception as e:
            print(f"Error searching rooms: {e}")
            return []
    
    def get_room_by_collection(self, collection_id: str) -> Optional[Dict[str, Any]]:
        """Get room by collection ID"""
        try:
            for room in self.rooms.values():
                if room['collection_id'] == collection_id:
                    return room
            return None
        except Exception as e:
            print(f"Error finding room by collection: {e}")
            return None

