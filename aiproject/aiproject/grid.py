from enum import Enum
import random
from typing import List, Tuple, Optional

class RoomType(Enum):
    POLICE_STATION = "Police Station"
    KRUSTY_KRAB = "Krusty Krab"
    CHUM_BUCKET = "Chum Bucket"
    JELLYFISH_FIELDS = "Jellyfish Fields"
    GOO_LAGOON = "Goo Lagoon"
    SPONGEBOB_HOUSE = "SpongeBob's Pineapple"
    PATRICK_HOUSE = "Patrick's Rock"
    SQUIDWARD_HOUSE = "Squidward's House"
    SANDY_TREEDOME = "Sandy's Treedome"
    MRS_PUFF_BOATING_SCHOOL = "Mrs. Puff's Boating School"

class RoomContent(Enum):
    EMPTY = "Empty"
    CLUE = "Clue"
    SUSPECT = "Suspect"

class Grid:
    def __init__(self, size: int = 5):
        self.size = size
        self.grid = [[None for _ in range(size)] for _ in range(size)]
        self.guilty_suspect = None
        self.trait_to_clue_map = {
            # Patrick Star traits
            "footprints_wrong_direction": "Footprints in the wrong direction",
            "half_eaten_snacks": "Half-eaten snacks",
            "broken_items": "Broken items",
            "hiding_under_rocks": "Signs of hiding under rocks",
            
            # Sandy Cheeks traits
            "cracked_helmet": "Cracked helmet pieces",
            "acorn_shells": "Acorn shells or science gear",
            "karate_damage": "Karate damage",
            "rope_marks": "Rope or lasso marks",
            
            # Squidward traits
            "clarinet_reeds": "Snapped clarinet reeds",
            "noise_complaints": "Noise complaints",
            "angry_footprints": "Angry footprints",
            "paint_stains": "Paint stains or music sheets",
            
            # Mr. Krabs traits
            "coin_trails": "Coin trails or empty vaults",
            "claw_marks": "Claw marks",
            "torn_receipts": "Torn receipts",
            "krabby_patty_smell": "Smell of chum or Krabby Patty",
            
            # Mrs. Puff traits
            "broken_steering_wheels": "Broken steering wheels",
            "puff_scales": "Inflated fish odor or puff scales",
            "failed_test_papers": "Failed test papers",
            "tire_marks": "Tire marks and panic notes",
            
            # Plankton traits
            "tiny_footprints": "Tiny footprints",
            "broken_microchips": "Broken microchips or blueprints",
            "green_slime": "Green slime",
            "karen_parts": "Parts of Karen (computer wife)"
        }
        self.initialize_grid()
        
    def initialize_grid(self):
        """Initialize the grid with Bikini Bottom locations and content."""
        # First, place room types
        room_types = list(RoomType)
        
        # Make sure the Police Station is at the starting position (0,0)
        police_station_index = room_types.index(RoomType.POLICE_STATION)
        room_types.pop(police_station_index)
        
        for i in range(self.size):
            for j in range(self.size):
                if i == 0 and j == 0:
                    # Place Police Station at starting position
                    room_type = RoomType.POLICE_STATION
                else:
                    # Place random room types for other positions
                    room_type = random.choice(room_types)
                
                self.grid[i][j] = {
                    'type': room_type,
                    'content': RoomContent.EMPTY,
                    'visited': False,
                    'clue': None,
                    'suspect': None
                }
        
        # Place clues (3-5 clues)
        num_clues = random.randint(3, 5)
        for _ in range(num_clues):
            while True:
                i, j = random.randint(0, self.size-1), random.randint(0, self.size-1)
                # Don't place clues at the starting position
                if (i == 0 and j == 0) or self.grid[i][j]['content'] != RoomContent.EMPTY:
                    continue
                self.grid[i][j]['content'] = RoomContent.CLUE
                self.grid[i][j]['clue'] = self._generate_clue()
                break
        
        # Create a list of all suspects
        all_suspects = [
            {
                'name': "Patrick Star",
                'traits': random.sample([
                    "footprints_wrong_direction",
                    "half_eaten_snacks",
                    "broken_items",
                    "hiding_under_rocks"
                ], random.randint(2, 3))
            },
            {
                'name': "Sandy Cheeks",
                'traits': random.sample([
                    "cracked_helmet",
                    "acorn_shells",
                    "karate_damage",
                    "rope_marks"
                ], random.randint(2, 3))
            },
            {
                'name': "Squidward Tentacles",
                'traits': random.sample([
                    "clarinet_reeds",
                    "noise_complaints",
                    "angry_footprints",
                    "paint_stains"
                ], random.randint(2, 3))
            },
            {
                'name': "Mr. Krabs",
                'traits': random.sample([
                    "coin_trails",
                    "claw_marks",
                    "torn_receipts",
                    "krabby_patty_smell"
                ], random.randint(2, 3))
            },
            {
                'name': "Mrs. Puff",
                'traits': random.sample([
                    "broken_steering_wheels",
                    "puff_scales",
                    "failed_test_papers",
                    "tire_marks"
                ], random.randint(2, 3))
            },
            {
                'name': "Plankton",
                'traits': random.sample([
                    "tiny_footprints",
                    "broken_microchips",
                    "green_slime",
                    "karen_parts"
                ], random.randint(2, 3))
            }
        ]
        
        # Place all suspects on the map
        for suspect_data in all_suspects:
            attempts = 0
            placed = False
            
            while not placed and attempts < 20:  # Limit attempts to prevent infinite loop
                i, j = random.randint(0, self.size-1), random.randint(0, self.size-1)
                # Don't place suspects at the starting position or where there's already content
                if (i == 0 and j == 0) or self.grid[i][j]['content'] != RoomContent.EMPTY:
                    attempts += 1
                    continue
                    
                self.grid[i][j]['content'] = RoomContent.SUSPECT
                self.grid[i][j]['suspect'] = suspect_data
                placed = True
                
            # If we couldn't place this suspect after many attempts, replace a clue with the suspect
            if not placed:
                for i in range(self.size):
                    for j in range(self.size):
                        if self.grid[i][j]['content'] == RoomContent.CLUE:
                            self.grid[i][j]['content'] = RoomContent.SUSPECT
                            self.grid[i][j]['suspect'] = suspect_data
                            self.grid[i][j]['clue'] = None
                            placed = True
                            break
                    if placed:
                        break
    
    def _generate_clue(self) -> str:
        """Generate a random clue about a suspect's trait."""
        clues = [
            "Footprints in the wrong direction",
            "Half-eaten snacks",
            "Broken items",
            "Signs of hiding under rocks",
            "Cracked helmet pieces",
            "Acorn shells or science gear",
            "Karate damage",
            "Rope or lasso marks",
            "Snapped clarinet reeds",
            "Noise complaints",
            "Angry footprints",
            "Paint stains or music sheets",
            "Coin trails or empty vaults",
            "Claw marks",
            "Torn receipts",
            "Smell of chum or Krabby Patty",
            "Broken steering wheels",
            "Inflated fish odor or puff scales",
            "Failed test papers",
            "Tire marks and panic notes",
            "Tiny footprints",
            "Broken microchips or blueprints",
            "Green slime",
            "Parts of Karen (computer wife)"
        ]
        return random.choice(clues)
    
    def _generate_suspect(self) -> dict:
        """Generate a random suspect with traits."""
        suspects = [
            {
                'name': "Patrick Star",
                'traits': random.sample([
                    "footprints_wrong_direction",
                    "half_eaten_snacks",
                    "broken_items",
                    "hiding_under_rocks"
                ], random.randint(2, 3))
            },
            {
                'name': "Sandy Cheeks",
                'traits': random.sample([
                    "cracked_helmet",
                    "acorn_shells",
                    "karate_damage",
                    "rope_marks"
                ], random.randint(2, 3))
            },
            {
                'name': "Squidward Tentacles",
                'traits': random.sample([
                    "clarinet_reeds",
                    "noise_complaints",
                    "angry_footprints",
                    "paint_stains"
                ], random.randint(2, 3))
            },
            {
                'name': "Mr. Krabs",
                'traits': random.sample([
                    "coin_trails",
                    "claw_marks",
                    "torn_receipts",
                    "krabby_patty_smell"
                ], random.randint(2, 3))
            },
            {
                'name': "Mrs. Puff",
                'traits': random.sample([
                    "broken_steering_wheels",
                    "puff_scales",
                    "failed_test_papers",
                    "tire_marks"
                ], random.randint(2, 3))
            },
            {
                'name': "Plankton",
                'traits': random.sample([
                    "tiny_footprints",
                    "broken_microchips",
                    "green_slime",
                    "karen_parts"
                ], random.randint(2, 3))
            }
        ]
        return random.choice(suspects)
    
    def get_room(self, x: int, y: int) -> Optional[dict]:
        """Get the content of a room at the specified coordinates."""
        if 0 <= x < self.size and 0 <= y < self.size:
            # Ensure we're accessing the grid in the right order [y][x] since our grid is row-major
            return self.grid[y][x]
        return None
    
    def mark_visited(self, x: int, y: int):
        """Mark a room as visited."""
        if 0 <= x < self.size and 0 <= y < self.size:
            self.grid[y][x]['visited'] = True
    
    def is_valid_move(self, x: int, y: int) -> bool:
        """Check if a move to the specified coordinates is valid."""
        return 0 <= x < self.size and 0 <= y < self.size
    
    def get_adjacent_rooms(self, x: int, y: int) -> List[Tuple[int, int]]:
        """Get coordinates of adjacent rooms."""
        adjacent = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:  # right, down, left, up
            new_x, new_y = x + dx, y + dy
            if self.is_valid_move(new_x, new_y):
                adjacent.append((new_x, new_y))
        return adjacent
    
    def collect_clue(self, x: int, y: int) -> Optional[str]:
        """Collect a clue from a room and remove it."""
        if 0 <= x < self.size and 0 <= y < self.size:
            room = self.grid[y][x]
            if room['content'] == RoomContent.CLUE and room['clue']:
                clue = room['clue']
                room['content'] = RoomContent.EMPTY
                room['clue'] = None
                return clue
        return None
    
    def get_suspect(self, x: int, y: int) -> Optional[dict]:
        """Get suspect information from a room."""
        if 0 <= x < self.size and 0 <= y < self.size:
            room = self.grid[y][x]
            if room['content'] == RoomContent.SUSPECT:
                return room['suspect']
        return None
    
    def set_guilty_suspect(self, suspect):
        """Set the guilty suspect to generate appropriate clues."""
        self.guilty_suspect = suspect
        print(f"Grid: Setting guilty suspect to {suspect['name']} with traits: {suspect['traits']}")
        
        # Replace existing clues with ones that match the guilty suspect's traits
        self.replace_clues_with_guilty_suspect_traits()
    
    def replace_clues_with_guilty_suspect_traits(self):
        """Replace existing clues with ones that match the guilty suspect's traits."""
        if not self.guilty_suspect:
            return
            
        # Get the traits of the guilty suspect
        guilty_traits = self.guilty_suspect['traits'].copy()  # Make a copy to avoid modifying the original
        
        # Get all possible clues for the guilty suspect
        all_possible_clues = []
        
        # Add primary clues from the suspect's traits
        for trait in guilty_traits:
            clue_text = self.trait_to_clue_map.get(trait, f"Evidence of {trait}")
            all_possible_clues.append((trait, clue_text))
        
        # Add some additional clues that are related to the suspect but not direct traits
        suspect_name = self.guilty_suspect['name']
        if suspect_name == "Patrick Star":
            additional_clues = [
                ("patrick_related", "Pink color residue"),
                ("patrick_related", "Star-shaped footprints"),
                ("patrick_related", "Sand from under a rock")
            ]
        elif suspect_name == "Sandy Cheeks":
            additional_clues = [
                ("sandy_related", "Tree bark fragments"),
                ("sandy_related", "Scientific equipment"),
                ("sandy_related", "Karate glove fibers")
            ]
        elif suspect_name == "Squidward Tentacles":
            additional_clues = [
                ("squidward_related", "Blue color residue"),
                ("squidward_related", "Paintbrush hairs"),
                ("squidward_related", "Sheet music")
            ]
        elif suspect_name == "Mr. Krabs":
            additional_clues = [
                ("krabs_related", "Money bag fragments"),
                ("krabs_related", "Cash register residue"),
                ("krabs_related", "Red shell pieces")
            ]
        elif suspect_name == "Mrs. Puff":
            additional_clues = [
                ("puff_related", "Boat school chalk"),
                ("puff_related", "Deflated puffer spines"),
                ("puff_related", "Teaching materials")
            ]
        elif suspect_name == "Plankton":
            additional_clues = [
                ("plankton_related", "Computer parts"),
                ("plankton_related", "Microscopic footprints"),
                ("plankton_related", "Chum bucket residue"),
                ("plankton_related", "Evil plan notes")
            ]
        else:
            additional_clues = []
            
        all_possible_clues.extend(additional_clues)
        
        # Shuffle all possible clues to randomize selection
        random.shuffle(all_possible_clues)
        
        # Clear existing clues
        clue_positions = []
        for i in range(self.size):
            for j in range(self.size):
                if self.grid[i][j]['content'] == RoomContent.CLUE:
                    clue_positions.append((i, j))
                    # Reset the clue but keep the room marked as containing a clue
                    self.grid[i][j]['clue'] = None
        
        # Place the clues, trying to use as many unique clues as possible
        used_clues = set()
        for idx, (i_pos, j_pos) in enumerate(clue_positions):
            # Try to use a unique clue if possible
            for trait, clue_text in all_possible_clues:
                if clue_text not in used_clues:
                    self.grid[i_pos][j_pos]['clue'] = clue_text
                    used_clues.add(clue_text)
                    print(f"Placed unique clue: '{clue_text}' at position ({i_pos}, {j_pos})")
                    break
            else:
                # If all clues have been used, fall back to a random clue
                trait, clue_text = random.choice(all_possible_clues)
                self.grid[i_pos][j_pos]['clue'] = clue_text
                print(f"Placed repeat clue: '{clue_text}' at position ({i_pos}, {j_pos})") 