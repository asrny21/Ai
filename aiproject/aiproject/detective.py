from typing import List, Tuple, Optional, Set, Dict
from collections import deque
from grid import Grid, RoomContent, RoomType

class Detective:
    def __init__(self, grid: Grid, start_x: int = 0, start_y: int = 0):
        self.grid = grid
        self.x = start_x
        self.y = start_y
        self.collected_clues: List[str] = []
        self.visited_rooms: Set[Tuple[int, int]] = set()
        self.suspects_eliminated: Set[str] = set()
        self.current_room = self.grid.get_room(start_x, start_y)
        self.grid.mark_visited(start_x, start_y)
        self.visited_rooms.add((start_x, start_y))
        
        # Interrogation questions based on user's specification
        self.interrogation_questions = [
            "Did you hear a noise near SpongeBob's house last night?",
            "What was SpongeBob doing yesterday evening?",
            "Have you seen the Diamond Jellyfish Trophy before?"
        ]
        
        # Responses based on suspect traits and guilty/innocent status
        self.innocent_responses = [
            "Yes, I heard something strange!",
            "He was jellyfishing, like always.",
            "Of course! SpongeBob shows it off all the time."
        ]
        
        self.guilty_responses = [
            "Nope, didn't hear a thing!",
            "Uh… I think he was sleeping?",
            "No, I've never seen it."
        ]
    
    def move(self, direction: str) -> bool:
        """Move the detective in the specified direction."""
        dx, dy = 0, 0
        if direction.lower() == 'up':
            dy = -1
        elif direction.lower() == 'down':
            dy = 1
        elif direction.lower() == 'left':
            dx = -1
        elif direction.lower() == 'right':
            dx = 1
        else:
            return False
        
        new_x, new_y = self.x + dx, self.y + dy
        if self.grid.is_valid_move(new_x, new_y):
            self.x, self.y = new_x, new_y
            self.current_room = self.grid.get_room(new_x, new_y)
            self.grid.mark_visited(new_x, new_y)
            self.visited_rooms.add((new_x, new_y))
            return True
        return False
    
    def look(self) -> dict:
        """Examine the current room."""
        return {
            'type': self.current_room['type'].value,
            'content': self.current_room['content'].value,
            'visited': self.current_room['visited']
        }
    
    def collect_clue(self) -> Optional[str]:
        """Collect a clue from the current room."""
        clue = self.grid.collect_clue(self.x, self.y)
        if clue:
            self.collected_clues.append(clue)
        return clue
    
    def interrogate(self) -> Optional[Dict]:
        """Interrogate a suspect in the current room."""
        suspect = self.grid.get_suspect(self.x, self.y)
        if suspect:
            # Add interrogation responses to the suspect
            is_guilty = hasattr(self.grid, 'guilty_suspect') and self.grid.guilty_suspect and \
                       self.grid.guilty_suspect['name'] == suspect['name']
                       
            suspect['interrogation'] = []
            
            for i, question in enumerate(self.interrogation_questions):
                if is_guilty:
                    answer = self.guilty_responses[i]
                else:
                    answer = self.innocent_responses[i]
                
                suspect['interrogation'].append({
                    'question': question,
                    'answer': answer
                })
        return suspect
    
    def eliminate_suspect(self, suspect_name: str):
        """Mark a suspect as eliminated based on collected clues and logic."""
        self.suspects_eliminated.add(suspect_name)
    
    def get_position(self) -> Tuple[int, int]:
        """Get the current position of the detective."""
        return (self.x, self.y)
    
    def get_collected_clues(self) -> List[str]:
        """Get the list of collected clues."""
        return self.collected_clues
    
    def get_eliminated_suspects(self) -> Set[str]:
        """Get the set of eliminated suspects."""
        return self.suspects_eliminated
    
    def bfs_search(self, target_content: RoomContent) -> Optional[List[Tuple[int, int]]]:
        """Use BFS to find the shortest path to a room with specific content."""
        queue = deque([(self.x, self.y, [])])
        visited = {(self.x, self.y)}
        
        while queue:
            x, y, path = queue.popleft()  # Get the next node from the front of the queue
            current_room = self.grid.get_room(x, y)
            
            if current_room['content'] == target_content:
                return path
            
            for next_x, next_y in self.grid.get_adjacent_rooms(x, y):
                if (next_x, next_y) not in visited:
                    visited.add((next_x, next_y))
                    new_path = path + [(next_x, next_y)]
                    queue.append((next_x, next_y, new_path))  # Add new nodes to the end of the queue
        
        return None
    
    def auto_navigate(self, target_content: RoomContent) -> Optional[List[Tuple[int, int]]]:
        """Use BFS to find a path to a target room."""
        return self.bfs_search(target_content)
    
    def follow_path(self, path: List[Tuple[int, int]]) -> List[str]:
        """Follow a path and return the sequence of moves."""
        if not path:
            return []
        
        moves = []
        current_x, current_y = self.x, self.y
        
        for next_x, next_y in path:
            # Determine direction
            if next_x > current_x:
                moves.append("right")
            elif next_x < current_x:
                moves.append("left")
            elif next_y > current_y:
                moves.append("down")
            elif next_y < current_y:
                moves.append("up")
            
            # Update current position
            current_x, current_y = next_x, next_y
        
        return moves 