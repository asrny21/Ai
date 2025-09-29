# Suppress Pygame welcome message - must be before any pygame imports
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import sys
from typing import Tuple, Optional, Dict, List
import gc
import pygame
import random
import math
from grid import Grid, RoomType, RoomContent
from detective import Detective
from logic import LogicEngine

# Initialize Pygame
try:
    pygame.init()
    pygame.mixer.init()  # Initialize the mixer for audio
except pygame.error as e:
    print(f"Error initializing Pygame: {e}")
    sys.exit(1)

# Constants
WINDOW_SIZE = (1024, 768)
GRID_SIZE = 5
CELL_SIZE = 100
GRID_OFFSET = (60, 60)
PANEL_WIDTH = 380
MESSAGE_DURATION = 120  # frames (about 2 seconds at 60 FPS)

# Visual Effects Constants
NUM_BUBBLES = 30
BUBBLE_SPEED_RANGE = (0.5, 2.0)
BUBBLE_SIZE_RANGE = (3, 12)
WAVE_AMPLITUDE = 3
WAVE_FREQUENCY = 0.1
FADE_DURATION = 45  # frames (about 0.75 seconds at 60 FPS) - improved for smoother transitions
REFLECTION_HEIGHT = 100

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)  # Added for suspect avatar in interrogation dialog
CYAN = (0, 255, 255)
DARK_GRAY = (100, 100, 100)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)
LIGHTER_BLUE = (200, 235, 255)
SHADOW_COLOR = (50, 50, 50, 100)  # With alpha for shadow

# Water-themed colors
WATER_BLUE = (64, 164, 223)
WATER_DARK = (28, 107, 160)
WATER_LIGHT = (173, 216, 230)
WATER_HIGHLIGHT = (190, 233, 252)

# Game States
WELCOME_SCREEN = 0
STORY_SCREEN = 1
SUSPECTS_SCREEN = 2
GAME_SCREEN = 3

# Sound button constants
SOUND_BTN_SIZE = 40
SOUND_BTN_MARGIN = 10

class ToggleButton:
    """Button with two states that can toggle between them."""
    def __init__(self, x, y, size, on_icon, off_icon, is_on=True):
        self.rect = pygame.Rect(x, y, size, size)
        self.on_icon = on_icon
        self.off_icon = off_icon
        self.is_on = is_on
        self.is_hovered = False
        
    def draw(self, screen):
        # Draw the current icon based on state
        icon = self.on_icon if self.is_on else self.off_icon
        
        # Add hover effect
        if self.is_hovered:
            # Draw a subtle highlight around the button
            pygame.draw.rect(screen, WATER_HIGHLIGHT, 
                          pygame.Rect(self.rect.x-2, self.rect.y-2, 
                                     self.rect.width+4, self.rect.height+4),
                          border_radius=10)
        
        # Draw the button background (circular)
        pygame.draw.rect(screen, WATER_BLUE, self.rect, border_radius=10)
        pygame.draw.rect(screen, WATER_DARK, self.rect, 2, border_radius=10)
        
        # Draw the icon
        screen.blit(icon, (self.rect.x + (self.rect.width - icon.get_width()) // 2,
                         self.rect.y + (self.rect.height - icon.get_height()) // 2))
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.is_on = not self.is_on  # Toggle state
                return True
        return False

class Button:
    def __init__(self, x, y, width, height, text, color=WATER_BLUE, hover_color=WATER_DARK, text_color=WHITE):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.elevation = 4  # Default elevation for water effect
        self.dynamic_elevation = self.elevation
        self.original_y = y  # Store original y position for elevation effect
        self.pressed = False
        self.wave_offset = 0
        self.wave_direction = 1
        self.wave_speed = 0.2
        
    def draw(self, screen, font):
        # Calculate button position with elevation
        pos = self.rect.copy()
        pos.y = self.original_y + self.elevation - self.dynamic_elevation
        
        # Update wave animation
        self.wave_offset += self.wave_speed * self.wave_direction
        if self.wave_offset > 3 or self.wave_offset < 0:
            self.wave_direction *= -1
        
        # Draw water-like effect
        # Main button body with water color
        pygame.draw.rect(screen, self.color if not self.is_hovered else self.hover_color, 
                        pos, border_radius=15)
        
        # Create wave effect at the top (lighter blue area)
        wave_height = pos.height // 3
        wave_rect = pygame.Rect(pos.x, pos.y, pos.width, wave_height + self.wave_offset)
        pygame.draw.rect(screen, WATER_LIGHT, wave_rect, border_radius=15)
        
        # Add water highlights (small curved lines at the top)
        for i in range(3):
            highlight_x = pos.x + (i+1) * (pos.width // 4)
            highlight_y = pos.y + 5 + (self.wave_offset // 2)
            highlight_width = pos.width // 10
            highlight_height = 3
            pygame.draw.ellipse(screen, WATER_HIGHLIGHT, 
                             (highlight_x, highlight_y, highlight_width, highlight_height))
        
        # Add a slight transparency at the bottom for depth
        bottom_rect = pygame.Rect(pos.x, pos.y + pos.height - 8, pos.width, 8)
        pygame.draw.rect(screen, WATER_DARK, bottom_rect, border_radius=15)
        
        # Draw border
        pygame.draw.rect(screen, WATER_DARK, pos, 2, border_radius=15)
        
        # Draw text with slight wave effect
        text_surface = font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect()
        text_rect.center = (pos.centerx, pos.centery + self.wave_offset // 2)
        screen.blit(text_surface, text_rect)

    def check_hover(self, pos):
        # Check if mouse is hovering over button
        self.is_hovered = self.rect.collidepoint(pos)
        
        # Adjust elevation based on hover state
        if self.is_hovered:
            self.dynamic_elevation = self.elevation * 0.5  # Lower button slightly on hover
            self.wave_speed = 0.4  # Faster wave when hovered
        else:
            self.dynamic_elevation = self.elevation
            self.wave_speed = 0.2  # Normal wave speed
            self.pressed = False

    def is_clicked(self, pos, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.dynamic_elevation = 0  # Button completely pressed
                self.pressed = True
                return True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.pressed:
            self.dynamic_elevation = self.elevation
            self.pressed = False
        return False

class Bubble:
    """Bubble particle for underwater effect."""
    def __init__(self, x=None, y=None, size=None, speed=None):
        # Initialize with random values if not provided
        self.x = x if x is not None else random.randint(0, WINDOW_SIZE[0])
        self.y = y if y is not None else random.randint(0, WINDOW_SIZE[1])
        self.size = size if size is not None else random.randint(*BUBBLE_SIZE_RANGE)
        self.speed = speed if speed is not None else random.uniform(*BUBBLE_SPEED_RANGE)
        self.wobble = random.randint(-20, 20)
        self.wobble_direction = random.choice([-1, 1])
        self.wobble_speed = random.uniform(0.05, 0.2)
        self.wobble_count = random.uniform(0, 6.28)  # Random start phase (0 to 2π)
        self.alpha = random.randint(50, 200)  # Transparency
        
        # Pre-create the bubble surface for performance
        self.create_surface()
        
    def create_surface(self):
        """Pre-create the bubble surface to avoid recreating it every frame."""
        self.bubble_surface = pygame.Surface((self.size*2, self.size*2), pygame.SRCALPHA)
        
        # Draw outer bubble (ring)
        pygame.draw.circle(
            self.bubble_surface, 
            (255, 255, 255, self.alpha), 
            (self.size, self.size), 
            self.size
        )
        
        # Draw inner bubble (transparent center)
        pygame.draw.circle(
            self.bubble_surface, 
            (255, 255, 255, self.alpha//3), 
            (self.size, self.size), 
            self.size - max(2, self.size//3)
        )
        
        # Draw highlight (small white dot)
        highlight_size = max(1, self.size//4)
        pygame.draw.circle(
            self.bubble_surface, 
            (255, 255, 255, self.alpha + 55), 
            (self.size - highlight_size, self.size - highlight_size), 
            highlight_size
        )
        
    def update(self):
        # Move bubble upward
        self.y -= self.speed
        
        # Add wobble effect (side to side movement)
        self.wobble_count += self.wobble_speed
        self.x += math.sin(self.wobble_count) * 0.5 * self.wobble_direction
        
        # Reset if bubble goes off screen
        if self.y < -self.size * 2:
            self.y = WINDOW_SIZE[1] + self.size
            self.x = random.randint(0, WINDOW_SIZE[0])
            
    def draw(self, screen):
        # Use the pre-created bubble surface for better performance
        screen.blit(self.bubble_surface, (self.x - self.size, self.y - self.size))

class GameGUI:
    def __init__(self, grid: Grid, detective: Detective, logic_engine: LogicEngine):
        print("Initializing GUI...")
        try:
            self.grid = grid
            self.detective = detective
            self.logic_engine = logic_engine
            self.current_state = WELCOME_SCREEN
            
            # Initialize music
            try:
                # Use relative paths for better portability
                self.music_path = "music/Spongebob Sponge Monger (Meme Music) - Sound Effect for editing [TubeRipper.com].mp3"
                self.gameplay_music_path = "music/Spongebob 12th Street Rag (Ukulele Meme Music) - Sound Effect for editing [TubeRipper.com].mp3"
                self.sad_sound_path = "music/Spongebob Sad - Sound Effect(HD) [TubeRipper.com].mp3"
                
                # Load menu music
                pygame.mixer.music.load(self.music_path)
                
                # Start playing menu music automatically
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                
                self.music_playing = True
                self.current_music = "menu"  # Track which music is currently loaded
                self.sound_enabled = True  # Sound on by default
                self.music_paused = False  # Track if music is currently paused
                print("Music loaded successfully and playing")
            except Exception as e:
                print(f"Error loading music: {e}")
                self.music_playing = False
                self.sound_enabled = False
                self.music_paused = False
                
            # Initialize visual effects
            self.init_visual_effects()

            # Store information about the correct suspect for win condition
            self.correct_suspect = None
            # We'll get the correct suspect directly from the main Game in run()

            print("Creating game window...")
            self.screen = pygame.display.set_mode(WINDOW_SIZE)
            pygame.display.set_caption("SpongePop: Who Stole the Diamond?")
            print("Game window created successfully")

            # Initialize fonts with fallback
            try:
                print("Loading fonts...")
                self.font = pygame.font.Font(None, 28)  # Increased from 24
                self.title_font = pygame.font.Font(None, 40)  # Increased from 36
                self.button_font = pygame.font.Font(None, 34)  # Increased from 30
                print("Fonts loaded successfully")
            except pygame.error:
                print("Warning: Could not load fonts, using default")
                self.font = pygame.font.SysFont('arial', 28)
                self.title_font = pygame.font.SysFont('arial', 40)
                self.button_font = pygame.font.SysFont('arial', 34)
                
            # Create sound button icons
            self.sound_on_icon = self._create_sound_on_icon()
            self.sound_off_icon = self._create_sound_off_icon()
            
            # Create sound toggle button in top right corner
            button_x = WINDOW_SIZE[0] - SOUND_BTN_SIZE - SOUND_BTN_MARGIN
            button_y = SOUND_BTN_MARGIN
            self.sound_button = ToggleButton(
                button_x, button_y, SOUND_BTN_SIZE, 
                self.sound_on_icon, self.sound_off_icon, 
                is_on=self.sound_enabled
            )

            self.selected_suspect: Optional[str] = None
            self.message: Optional[str] = None
            self.message_timer = 0
            self.game_over = False

            # Create buttons for welcome screen
            self.welcome_buttons = [
                Button(300, 300, 200, 50, "Start Game"),
                Button(300, 370, 200, 50, "Story"),
                Button(300, 440, 200, 50, "Suspects")
            ]

            # Create back buttons for story and suspects screens
            self.back_button = Button(50, 520, 120, 50, "Back")
            
            # Create a more 3D layout for welcome buttons
            button_width = 220
            button_height = 60
            center_x = WINDOW_SIZE[0] // 2 - button_width // 2
            
            # Adjust welcome buttons with improved spacing and size
            self.welcome_buttons = [
                Button(center_x, 300, button_width, button_height, "Start Game", 
                       color=LIGHT_BLUE, hover_color=BLUE),
                Button(center_x, 380, button_width, button_height, "Story",
                       color=LIGHT_BLUE, hover_color=BLUE),
                Button(center_x, 460, button_width, button_height, "Suspects",
                       color=LIGHT_BLUE, hover_color=BLUE)
            ]
            
            # Create improved back button
            self.back_button = Button(50, 520, 140, 50, "Back", 
                                     color=LIGHT_BLUE, hover_color=BLUE)
            
            # Adjust welcome buttons with improved spacing and size
            self.welcome_buttons = [
                Button(center_x, 300, button_width, button_height, "Start Game", 
                       color=WATER_BLUE, hover_color=WATER_DARK),
                Button(center_x, 380, button_width, button_height, "Story",
                       color=WATER_BLUE, hover_color=WATER_DARK),
                Button(center_x, 460, button_width, button_height, "Suspects",
                       color=WATER_BLUE, hover_color=WATER_DARK)
            ]
            
            # Create improved back button
            self.back_button = Button(50, 520, 140, 50, "Back", 
                                     color=WATER_BLUE, hover_color=WATER_DARK)

            # Load images
            self._load_images()

            # Create game objects
            print("Creating game objects...")
            self._create_game_objects()
            print("Game objects created successfully")

            # Create auto-navigation buttons for BFS pathfinding
            # Position the buttons in the panel instead of at fixed coordinates
            panel_x = GRID_OFFSET[0] + GRID_SIZE*CELL_SIZE + 20
            button_width = 280
            button_height = 45
            # The Find Clue button will be created when needed, just like the Interrogate and Accuse buttons
            
            self.auto_path = []
            self.auto_move_timer = 0
            self.highlight_effect = None

        except Exception as e:
            print(f"Error initializing GUI: {e}")
            import traceback
            traceback.print_exc()
            pygame.quit()
            sys.exit(1)

    def _load_images(self):
        """Load all required images."""
        try:
            # Create a directory to save temp images
            if not os.path.exists('temp_images'):
                os.makedirs('temp_images')

            # Welcome screen image
            welcome_path = 'temp_images/welcome.png'
            if not os.path.exists(welcome_path):
                self._create_welcome_image()
            self.welcome_image = self._create_temp_image(welcome_path)

            # Story screen image
            story_path = 'temp_images/story.png'
            if not os.path.exists(story_path):
                self._create_story_image()
            self.story_image = self._create_temp_image(story_path)

            # Suspects screen image
            suspects_path = 'temp_images/suspects.png'
            if not os.path.exists(suspects_path):
                self._create_suspects_image()
            self.suspects_image = self._create_temp_image(suspects_path)

            # SpongeBob character image
            spongebob_path = 'temp_images/spongebob.png'
            if not os.path.exists(spongebob_path):
                self._create_spongebob_image()
                
            # Load character images for suspects
            self.suspect_images = {}
            # Define the mapping between character names and their image files
            character_files = {
                "Patrick Star": "patrik.png",
                "Sandy Cheeks": "sandy.png",
                "Squidward Tentacles": "squidward.png",
                "Mr. Krabs": "krab.png",
                "Mrs. Puff": "puff.png",
                "Plankton": "plankton.png"
            }
            
            # Load each character image
            for name, filename in character_files.items():
                try:
                    img_path = f"temp_images/{filename}"
                    if os.path.exists(img_path):
                        # Load and scale the image to fit the cell size with better clarity
                        image = pygame.image.load(img_path)
                        # Make images closer to cell size for better visibility
                        image = pygame.transform.scale(image, (CELL_SIZE - 6, CELL_SIZE - 6))
                        self.suspect_images[name] = image
                        print(f"Loaded suspect image: {name}")
                    else:
                        print(f"Warning: Image file not found for {name}: {img_path}")
                except Exception as e:
                    print(f"Error loading image for {name}: {e}")

        except Exception as e:
            print(f"Error loading images: {e}")
            raise

    def _create_temp_image(self, filename):
        """Create a placeholder surface that will be replaced by user uploaded images."""
        surface = pygame.Surface(WINDOW_SIZE)
        surface.fill(LIGHT_BLUE)
        try:
            # If the image file exists, load it
            if os.path.exists(filename):
                return pygame.image.load(filename)
        except:
            pass
        return surface

    def _create_welcome_image(self):
        """Create the welcome screen image."""
        try:
            # Create a pygame surface with the image dimensions
            surface = pygame.Surface(WINDOW_SIZE)
            surface.fill(LIGHT_BLUE)  # Light blue background

            # Add text
            font = pygame.font.SysFont('arial', 36)
            text = font.render("SpongePop: Who Stole the Diamond?", True, BLACK)
            surface.blit(text, (150, 50))

            # Save the image
            pygame.image.save(surface, 'temp_images/welcome.png')
            print("Welcome image created successfully!")
        except Exception as e:
            print(f"Error creating welcome image: {e}")

    def _create_story_image(self):
        """Create the story screen image."""
        try:
            # Create a pygame surface with the image dimensions
            surface = pygame.Surface(WINDOW_SIZE)
            surface.fill(LIGHT_BLUE)  # Light blue background

            # Add text
            font = pygame.font.SysFont('arial', 36)
            title = font.render("Story & How to Play", True, BLACK)
            surface.blit(title, (250, 30))

            # Story text
            small_font = pygame.font.SysFont('arial', 20)
            story_lines = [
                "One sunny morning in Bikini Bottom, SpongeBob discovered his prized Diamond",
                "Jellyfish Trophy was missing! Determined to find the thief, he grabbed",
                "his bubble-wrap detective hat and called all his friends for questioning.",
                "The mystery had begun!"
            ]

            y = 100
            for line in story_lines:
                text = small_font.render(line, True, BLACK)
                surface.blit(text, (100, y))
                y += 30

            # How to play
            y = 250
            title = font.render("How to Play", True, BLACK)
            surface.blit(title, (300, y))

            instructions = [
                "1. Start the Game: You begin at the Police Station in Bikini Bottom.",
                "2. Navigate the Map: Use arrow keys or click adjacent cells to move.",
                "3. Explore Rooms: Enter rooms to collect clues or question suspects.",
                "4. Analyze Clues: Match clues to suspect profiles.",
                "5. Make an Accusation: When you have at least 3 clues, accuse a suspect.",
                "6. Win the Game: Accuse the correct suspect to solve the mystery!"
            ]

            y = 300
            for line in instructions:
                text = small_font.render(line, True, BLACK)
                surface.blit(text, (100, y))
                y += 30

            # Save the image
            pygame.image.save(surface, 'temp_images/story.png')
            print("Story image created successfully!")
        except Exception as e:
            print(f"Error creating story image: {e}")

    def _create_suspects_image(self):
        """Create the suspects screen image."""
        try:
            # Create a pygame surface with the image dimensions
            surface = pygame.Surface(WINDOW_SIZE)
            surface.fill(LIGHT_BLUE)  # Light blue background

            # Add title
            font = pygame.font.SysFont('arial', 36)
            title = font.render("Suspects & Clues", True, BLACK)
            surface.blit(title, (300, 30))

            # Add suspects
            small_font = pygame.font.SysFont('arial', 20)
            bold_font = pygame.font.SysFont('arial', 24, bold=True)

            suspects = [
                {
                    "name": "Patrick Star",
                    "clues": [
                        "Footprints in the wrong direction",
                        "Half-eaten snacks",
                        "Broken items",
                        "Signs of hiding under rocks"
                    ]
                },
                {
                    "name": "Sandy Cheeks",
                    "clues": [
                        "Cracked helmet pieces",
                        "Acorn shells or science gear",
                        "Karate damage",
                        "Rope or lasso marks"
                    ]
                },
                {
                    "name": "Squidward Tentacles",
                    "clues": [
                        "Snapped clarinet reeds",
                        "Noise complaints",
                        "Angry footprints",
                        "Paint stains or music sheets"
                    ]
                },
                {
                    "name": "Mr. Krabs",
                    "clues": [
                        "Coin trails or empty vaults",
                        "Claw marks",
                        "Torn receipts",
                        "Smell of chum or Krabby Patty"
                    ]
                },
                {
                    "name": "Mrs. Puff",
                    "clues": [
                        "Broken steering wheels",
                        "Inflated fish odor or puff scales",
                        "Failed test papers",
                        "Tire marks and panic notes"
                    ]
                },
                {
                    "name": "Plankton",
                    "clues": [
                        "Tiny footprints",
                        "Broken microchips or blueprints",
                        "Green slime",
                        "Parts of Karen (his computer wife)"
                    ]
                }
            ]

            x_left = 50
            x_right = 450
            y = 80

            for i, suspect in enumerate(suspects):
                # Position suspects in two columns
                x = x_left if i % 2 == 0 else x_right

                # Start a new row after every 2 suspects
                if i % 2 == 0 and i > 0:
                    y += 180

                # Draw suspect name
                name_text = bold_font.render(suspect["name"], True, BLACK)
                surface.blit(name_text, (x, y))

                # Draw suspect clues
                clue_y = y + 30
                for clue in suspect["clues"]:
                    clue_text = small_font.render(f"• {clue}", True, BLACK)
                    surface.blit(clue_text, (x + 20, clue_y))
                    clue_y += 25

            # Save the image
            pygame.image.save(surface, 'temp_images/suspects.png')
            print("Suspects image created successfully!")
        except Exception as e:
            print(f"Error creating suspects image: {e}")

    def _create_spongebob_character(self) -> pygame.Surface:
        """Create a Spongebob character surface, either from PNG or drawn."""
        try:
            # Try to load the Spongebob PNG file
            spongebob_png_path = 'temp_images/spongebob.png'

            # Check if the file exists
            if os.path.exists(spongebob_png_path):
                print(f"Loading Spongebob image from {spongebob_png_path}")
                # Load the image
                spongebob_image = pygame.image.load(spongebob_png_path)

                # Scale the image to fit the cell size
                spongebob_image = pygame.transform.scale(spongebob_image, (CELL_SIZE - 6, CELL_SIZE - 6))
                return spongebob_image
            else:
                print(f"Spongebob image not found at {spongebob_png_path}, using drawn character")
                # If file doesn't exist, draw the character
                return self._draw_spongebob_character()

        except Exception as e:
            print(f"Error loading Spongebob image: {e}")
            # Fallback to drawn character
            return self._draw_spongebob_character()

    def _draw_spongebob_character(self) -> pygame.Surface:
        """Draw a Spongebob-like character."""
        try:
            # Create a surface for Spongebob
            surface = pygame.Surface((CELL_SIZE-10, CELL_SIZE-10))
            surface.fill(YELLOW)  # Spongebob's yellow color

            # Draw Spongebob's features

            # Draw eyes (white circles with black pupils)
            eye_radius = 10
            pygame.draw.circle(surface, WHITE, (20, 20), eye_radius)  # Left eye
            pygame.draw.circle(surface, WHITE, (50, 20), eye_radius)  # Right eye
            pygame.draw.circle(surface, BLACK, (20, 20), 5)  # Left pupil
            pygame.draw.circle(surface, BLACK, (50, 20), 5)  # Right pupil

            # Draw mouth (curved line)
            pygame.draw.arc(surface, BLACK, (15, 30, 40, 20), 0, 3.14, 2)

            # Draw some spots on the sponge
            pygame.draw.circle(surface, DARK_GRAY, (10, 50), 3)
            pygame.draw.circle(surface, DARK_GRAY, (60, 40), 3)
            pygame.draw.circle(surface, DARK_GRAY, (30, 60), 3)

            return surface
        except pygame.error as e:
            print(f"Error creating Spongebob character: {e}")
            # Fallback to simple surface
            fallback = pygame.Surface((CELL_SIZE-10, CELL_SIZE-10))
            fallback.fill(YELLOW)
            return fallback

    def update_image(self, image_type, image_data):
        """Update the image with user provided data."""
        if image_type == "welcome":
            self.welcome_image = image_data
        elif image_type == "story":
            self.story_image = image_data
        elif image_type == "suspects":
            self.suspects_image = image_data

    def _create_game_objects(self):
        """Create game objects and surfaces."""
        try:
            # Create game assets using smaller sprites for better performance
            self.images = {
                'floor': self._create_surface('floor', WATER_LIGHT),
                'wall': self._create_surface('wall', WATER_DARK),
                'hero': self._create_detective_character(),
                'sponge_pop': self._create_spongebob_character(),
                'clue': self._create_surface('clue', YELLOW),
                'suspect': self._create_surface('suspect', RED),
                'police_station': self._create_surface('police_station', GREEN),
            }

            # Add text to surfaces
            self._add_text_to_surfaces()

        except Exception as e:
            print(f"Error creating game objects: {e}")
            raise

    def _create_detective_character(self) -> pygame.Surface:
        """Create a detective character surface, either from PNG or drawn."""
        try:
            # Try to load the detective PNG file
            detective_png_path = 'temp_images/detective.png'

            # Check if the file exists
            if os.path.exists(detective_png_path):
                print(f"Loading detective image from {detective_png_path}")
                # Load the image
                detective_image = pygame.image.load(detective_png_path)

                # Scale the image to fit the cell size
                detective_image = pygame.transform.scale(detective_image, (CELL_SIZE - 6, CELL_SIZE - 6))
                return detective_image
            else:
                print(f"Detective image not found at {detective_png_path}, using drawn character")
                # If file doesn't exist, draw the character
                return self._draw_detective_character()

        except Exception as e:
            print(f"Error loading detective image: {e}")
            # Fallback to drawn character
            return self._draw_detective_character()

    def _draw_detective_character(self) -> pygame.Surface:
        """Draw a detective-like character."""
        try:
            # Create a surface for detective
            surface = pygame.Surface((CELL_SIZE-10, CELL_SIZE-10))
            surface.fill(YELLOW)  # Detective's yellow color

            # Draw detective's features

            # Draw eyes (white circles with black pupils)
            eye_radius = 10
            pygame.draw.circle(surface, WHITE, (20, 20), eye_radius)  # Left eye
            pygame.draw.circle(surface, WHITE, (50, 20), eye_radius)  # Right eye
            pygame.draw.circle(surface, BLACK, (20, 20), 5)  # Left pupil
            pygame.draw.circle(surface, BLACK, (50, 20), 5)  # Right pupil

            # Draw mouth (curved line)
            pygame.draw.arc(surface, BLACK, (15, 30, 40, 20), 0, 3.14, 2)

            # Draw some spots on the detective
            pygame.draw.circle(surface, DARK_GRAY, (10, 50), 3)
            pygame.draw.circle(surface, DARK_GRAY, (60, 40), 3)
            pygame.draw.circle(surface, DARK_GRAY, (30, 60), 3)

            return surface
        except pygame.error as e:
            print(f"Error creating detective character: {e}")
            # Fallback to simple surface
            fallback = pygame.Surface((CELL_SIZE-10, CELL_SIZE-10))
            fallback.fill(YELLOW)
            return fallback

    def _create_surface(self, name: str, color: Tuple[int, int, int]) -> pygame.Surface:
        """Create a surface for a game object."""
        try:
            surface = pygame.Surface((CELL_SIZE - 6, CELL_SIZE - 6))
            surface.fill(color)
            return surface
        except pygame.error as e:
            print(f"Error creating surface for {name}: {e}")
            raise

    def _add_text_to_surfaces(self):
        """Add text labels to game object surfaces."""
        try:
            # Do not add text to detective surface anymore as it has a graphical representation

            # Add text to clue surface
            text = self.font.render("?", True, BLACK)
            text_rect = text.get_rect(center=((CELL_SIZE-10)//2, (CELL_SIZE-10)//2))
            self.images['clue'].blit(text, text_rect)

            # Add text to suspect surface
            text = self.font.render("S", True, WHITE)
            text_rect = text.get_rect(center=((CELL_SIZE-10)//2, (CELL_SIZE-10)//2))
            self.images['suspect'].blit(text, text_rect)

        except pygame.error as e:
            print(f"Error adding text to surfaces: {e}")
            # Continue without text if there's an error

    def _create_sound_on_icon(self):
        """Create a sound ON icon."""
        icon = pygame.Surface((24, 24), pygame.SRCALPHA)
        icon.fill((0, 0, 0, 0))  # Transparent background
        
        # Draw speaker
        pygame.draw.polygon(icon, WHITE, [(4, 12), (10, 6), (10, 18), (4, 12)])
        pygame.draw.rect(icon, WHITE, (2, 9, 4, 6))
        
        # Draw sound waves
        pygame.draw.arc(icon, WHITE, (11, 6, 5, 12), -0.5, 0.5, 2)
        pygame.draw.arc(icon, WHITE, (14, 4, 6, 16), -0.5, 0.5, 2)
        pygame.draw.arc(icon, WHITE, (17, 2, 7, 20), -0.5, 0.5, 2)
        
        return icon
        
    def _create_sound_off_icon(self):
        """Create a sound OFF icon."""
        icon = pygame.Surface((24, 24), pygame.SRCALPHA)
        icon.fill((0, 0, 0, 0))  # Transparent background
        
        # Draw speaker
        pygame.draw.polygon(icon, WHITE, [(4, 12), (10, 6), (10, 18), (4, 12)])
        pygame.draw.rect(icon, WHITE, (2, 9, 4, 6))
        
        # Draw X over speaker
        pygame.draw.line(icon, RED, (14, 8), (20, 16), 2)
        pygame.draw.line(icon, RED, (14, 16), (20, 8), 2)
        
        return icon

    def init_visual_effects(self):
        """Initialize visual effects for water theme."""
        try:
            import random
            import math
            
            # Initialize bubbles
            self.bubbles = [Bubble() for _ in range(NUM_BUBBLES)]
            
            # Wave animation variables
            self.wave_offset = 0
            self.wave_direction = 1
            
            # Screen transition variables
            self.transition_frames = 0
            self.transition_max_frames = FADE_DURATION
            self.transition_target_state = None
            self.transition_surface = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
            self.in_transition = False
            
            # Water reflection variables
            self.reflection_offset = 0
            self.reflection_speed = 0.2
            
            print("Visual effects initialized")
        except Exception as e:
            print(f"Error initializing visual effects: {e}")
            
    def update_visual_effects(self):
        """Update all visual effects."""
        try:
            # Update screen transition if active
            if self.in_transition:
                self.transition_frames += 1
                
                # Update transition bubbles
                if hasattr(self, 'transition_bubbles'):
                    # Keep only bubbles that are still visible
                    visible_bubbles = []
                    for bubble in self.transition_bubbles:
                        if bubble.y + bubble.size > 0:
                            visible_bubbles.append(bubble)
                    self.transition_bubbles = visible_bubbles
                    
                    # Add new bubbles occasionally
                    if len(self.transition_bubbles) < 15 and random.random() < 0.2:
                        new_bubble = Bubble(
                            x=random.randint(0, WINDOW_SIZE[0]),
                            y=WINDOW_SIZE[1] + random.randint(5, 20),
                            size=random.randint(BUBBLE_SIZE_RANGE[0], BUBBLE_SIZE_RANGE[1] * 2),
                            speed=random.uniform(BUBBLE_SPEED_RANGE[0] * 2, BUBBLE_SPEED_RANGE[1] * 3)
                        )
                        self.transition_bubbles.append(new_bubble)
                
                if self.transition_frames >= self.transition_max_frames:
                    self.in_transition = False
                    if self.transition_target_state is not None:
                        self.current_state = self.transition_target_state
                        self.transition_target_state = None
                        
            # Occasionally add new bubbles but limit frequency
            elif random.random() < 0.01 and len(self.bubbles) < NUM_BUBBLES:
                new_bubble = Bubble()
                self.bubbles.append(new_bubble)
                
            # Remove bubbles that are off-screen
            i = 0
            while i < len(self.bubbles):
                if self.bubbles[i].y < -self.bubbles[i].size * 2:
                    self.bubbles.pop(i)
                else:
                    i += 1
                
        except Exception as e:
            print(f"Error updating visual effects: {e}")
            
    def draw_bubbles(self):
        """Draw ambient bubble particles (not transition bubbles)."""
        try:
            # Don't draw regular bubbles during transitions
            if self.in_transition:
                return
            
            # Update and draw each bubble
            for bubble in self.bubbles:
                bubble.update()
                bubble.draw(self.screen)
        except Exception as e:
            print(f"Error drawing bubbles: {e}")
            
    def draw_water_reflection(self):
        """Draw water reflection at the bottom of the screen."""
        # Disabled to avoid issues
        pass

    def draw_wave_effect_on_grid(self):
        """Draw wave animation effect on grid cells."""
        # DISABLED - Wave effect removed per user request as indicated in the image
        pass

    def draw_welcome_screen(self):
        """Draw the welcome screen."""
        try:
            # Ensure we're playing the menu music if sound is enabled
            if self.sound_enabled:
                if not self.music_playing or self.current_music != "menu":
                    try:
                        # If music is paused, unpause it
                        if self.music_paused:
                            pygame.mixer.music.unpause()
                            self.music_playing = True
                            self.music_paused = False
                            print("Music unpaused")
                        else:
                            # Need to load/start menu music
                            pygame.mixer.music.stop()
                            pygame.mixer.music.load(self.music_path)
                            pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                            self.music_playing = True
                            self.current_music = "menu"
                            print("Menu music started")
                    except Exception as e:
                        print(f"Error playing menu music: {e}")
                elif not pygame.mixer.music.get_busy() and self.music_playing:
                    # Music should be playing but isn't - restart it
                    try:
                        pygame.mixer.music.play(-1)
                        print("Restarted menu music")
                    except Exception as e:
                        print(f"Error restarting music: {e}")
            
            # Create a copy of the welcome image to apply wave effect
            welcome_img = pygame.transform.scale(self.welcome_image, WINDOW_SIZE)
            welcome_surface = welcome_img.copy()
            
            # Apply subtle wave distortion to welcome image
            wave_time = pygame.time.get_ticks() / 1000  # Time in seconds
            wave_height = 3  # Small wave height
            wave_length = 120  # Longer wave length for gentler effect
            
            # Apply distortion only to the water portion (bottom half of screen)
            start_y = WINDOW_SIZE[1] // 2
            for y in range(start_y, WINDOW_SIZE[1], 2):
                # Calculate wave offset based on position and time
                wave_offset = int(math.sin((y - start_y) / wave_length + wave_time) * wave_height)
                
                # Create source and destination rectangles for the wave effect
                rect_src = pygame.Rect(0, y, WINDOW_SIZE[0], 2)
                rect_dst = pygame.Rect(wave_offset, y, WINDOW_SIZE[0], 2)
                welcome_surface.blit(welcome_img, rect_dst, rect_src)
            
            # Draw the welcome image with wave effect
            self.screen.blit(welcome_surface, (0, 0))

            # Draw buttons
            for button in self.welcome_buttons:
                button.draw(self.screen, self.button_font)
                
            # Draw sound toggle button
            self.sound_button.draw(self.screen)
                        
        except Exception as e:
            print(f"Error drawing welcome screen: {e}")

    def draw_story_screen(self):
        """Draw the story screen."""
        try:
            # Create a copy of the story image to apply wave effect
            story_img = pygame.transform.scale(self.story_image, WINDOW_SIZE)
            story_surface = story_img.copy()
            
            # Apply subtle wave distortion to edges
            wave_time = pygame.time.get_ticks() / 1000  # Time in seconds
            wave_height = 2  # Even smaller wave height for subtle effect
            wave_length = 150  # Longer wave length for gentler effect
            
            # Apply distortion to bottom edge
            start_y = int(WINDOW_SIZE[1] * 0.8)  # Apply only to bottom 20%
            for y in range(start_y, WINDOW_SIZE[1], 2):
                wave_offset = int(math.sin((y - start_y) / wave_length + wave_time) * wave_height)
                rect_src = pygame.Rect(0, y, WINDOW_SIZE[0], 2)
                rect_dst = pygame.Rect(wave_offset, y, WINDOW_SIZE[0], 2)
                story_surface.blit(story_img, rect_dst, rect_src)
            
            # Draw the story image with subtle wave effect
            self.screen.blit(story_surface, (0, 0))

            # Draw back button
            self.back_button.draw(self.screen, self.button_font)
            
            # Draw sound toggle button
            self.sound_button.draw(self.screen)
            
        except Exception as e:
            print(f"Error drawing story screen: {e}")

    def draw_suspects_screen(self):
        """Draw the suspects screen."""
        try:
            # Create a copy of the suspects image to apply wave effect
            suspects_img = pygame.transform.scale(self.suspects_image, WINDOW_SIZE)
            suspects_surface = suspects_img.copy()
            
            # Apply subtle wave distortion to the bottom
            wave_time = pygame.time.get_ticks() / 1000  # Time in seconds
            wave_height = 2  # Small wave height
            wave_length = 130  # Wave length
            
            # Apply distortion to bottom of screen
            start_y = int(WINDOW_SIZE[1] * 0.7)  # Apply only to bottom 30%
            for y in range(start_y, WINDOW_SIZE[1], 2):
                wave_offset = int(math.cos((y - start_y) / wave_length + wave_time * 0.8) * wave_height)
                rect_src = pygame.Rect(0, y, WINDOW_SIZE[0], 2)
                rect_dst = pygame.Rect(wave_offset, y, WINDOW_SIZE[0], 2)
                suspects_surface.blit(suspects_img, rect_dst, rect_src)
            
            # Draw the suspects image with wave effect
            self.screen.blit(suspects_surface, (0, 0))

            # Draw back button
            self.back_button.draw(self.screen, self.button_font)
            
            # Draw sound toggle button
            self.sound_button.draw(self.screen)
            
        except Exception as e:
            print(f"Error drawing suspects screen: {e}")

    def draw_game_screen(self):
        """Draw the game screen."""
        try:
            # If transitioning to game screen, make sure gameplay music is playing if enabled
            if self.sound_enabled:
                try:
                    # Only switch music if we're not already playing gameplay music
                    if self.current_music != "gameplay" or not self.music_playing:
                        # Ensure music transitions smoothly
                        pygame.mixer.music.fadeout(500)  # Fade out current music over 500ms
                        
                        # Load and play gameplay music
                        pygame.mixer.music.load(self.gameplay_music_path)
                        pygame.mixer.music.play(-1)  # Loop indefinitely
                        self.music_playing = True
                        self.current_music = "gameplay"
                        print("Gameplay music started")
                    elif self.music_paused:
                        # If gameplay music is paused, unpause it
                        pygame.mixer.music.unpause()
                        self.music_playing = True
                        self.music_paused = False
                        print("Gameplay music unpaused")
                    elif not pygame.mixer.music.get_busy():
                        # If music should be playing but isn't, restart it
                        pygame.mixer.music.play(-1)
                        print("Restarted gameplay music")
                except Exception as e:
                    print(f"Error handling gameplay music: {e}")
            
            # Draw background
            self.screen.fill(LIGHT_BLUE)

            # Draw the game grid
            self.draw_grid()

            # Draw the info panel
            self.draw_panel()
            
            # Draw sound toggle button
            self.sound_button.draw(self.screen)

        except Exception as e:
            print(f"Error drawing game screen: {e}")

    def draw_grid(self):
        """Draw the game grid."""
        try:
            # Draw grid background with sand image
            grid_rect = pygame.Rect(GRID_OFFSET[0], GRID_OFFSET[1],
                                  GRID_SIZE * CELL_SIZE, GRID_SIZE * CELL_SIZE)
            
            # Load sand background image if not already loaded
            if not hasattr(self, 'sand_background'):
                try:
                    sand_path = 'temp_images/spongebob_sand_.png'
                    if os.path.exists(sand_path):
                        self.sand_background = pygame.image.load(sand_path)
                        self.sand_background = pygame.transform.scale(self.sand_background, 
                                                                 (GRID_SIZE * CELL_SIZE, GRID_SIZE * CELL_SIZE))
                    else:
                        print("Sand background not found, using default white background")
                        self.sand_background = None
                except Exception as e:
                    print(f"Error loading sand background: {e}")
                    self.sand_background = None
                    
            # Draw either the sand image or white background
            if hasattr(self, 'sand_background') and self.sand_background:
                self.screen.blit(self.sand_background, grid_rect)
            else:
                pygame.draw.rect(self.screen, WHITE, grid_rect)

            # Draw grid lines
            for i in range(GRID_SIZE + 1):
                # Vertical lines
                pygame.draw.line(self.screen, BLACK,
                               (GRID_OFFSET[0] + i * CELL_SIZE, GRID_OFFSET[1]),
                               (GRID_OFFSET[0] + i * CELL_SIZE, GRID_OFFSET[1] + GRID_SIZE * CELL_SIZE))
                # Horizontal lines
                pygame.draw.line(self.screen, BLACK,
                               (GRID_OFFSET[0], GRID_OFFSET[1] + i * CELL_SIZE),
                               (GRID_OFFSET[0] + GRID_SIZE * CELL_SIZE, GRID_OFFSET[1] + i * CELL_SIZE))

            # Draw wave effect on grid lines (this will overlay the regular grid lines)
            self.draw_wave_effect_on_grid()
            
            # Draw visited path with more visible outline
            for i in range(GRID_SIZE):
                for j in range(GRID_SIZE):
                    room = self.grid.get_room(j, i)
                    if room and room['visited']:
                        room_x = GRID_OFFSET[0] + j * CELL_SIZE
                        room_y = GRID_OFFSET[1] + i * CELL_SIZE
                        
                        # Draw a more visible path outline
                        outline_rect = pygame.Rect(room_x + 3, room_y + 3, CELL_SIZE - 6, CELL_SIZE - 6)
                        pygame.draw.rect(self.screen, BLUE, outline_rect, 3)

            # Draw rooms and their contents
            for i in range(GRID_SIZE):
                for j in range(GRID_SIZE):
                    self._draw_room(j, i)

            # Draw Sponge Pop
            self._draw_sponge_pop()
            
            # Draw auto-navigation path if active
            if hasattr(self, 'auto_path') and self.auto_path:
                self._draw_path_preview()
                
            # Draw highlight effect if active
            if hasattr(self, 'highlight_effect') and self.highlight_effect:
                # Create a surface for the transparent highlight
                highlight_surface = pygame.Surface((WINDOW_SIZE[0], WINDOW_SIZE[1]), pygame.SRCALPHA)
                
                # Draw highlight circle
                pygame.draw.circle(
                    highlight_surface,
                    self.highlight_effect['color'],
                    self.highlight_effect['pos'],
                    int(self.highlight_effect['radius'])
                )
                
                # Apply the highlight to the screen
                self.screen.blit(highlight_surface, (0, 0))
                
                # Update animation frame
                self.highlight_effect['frame'] += 1
                
                # Remove effect when animation completes
                if self.highlight_effect['frame'] >= self.highlight_effect['max_frames']:
                    self.highlight_effect = None

        except Exception as e:
            print(f"Error drawing grid: {e}")
            
    def _draw_path_preview(self):
        """Draw a preview of the auto-navigation path."""
        if not self.auto_path:
            return
            
        current_x, current_y = self.detective.get_position()
        x, y = current_x, current_y
        prev_pos = (x, y)  # Initialize prev_pos with the starting position
        
        # Draw each step in the path
        for i, direction in enumerate(self.auto_path):
            # Calculate next position based on direction
            if direction == 'up':
                y -= 1
            elif direction == 'down':
                y += 1
            elif direction == 'left':
                x -= 1
            elif direction == 'right':
                x += 1
                
            # Calculate screen position
            screen_x = GRID_OFFSET[0] + x * CELL_SIZE + CELL_SIZE // 2
            screen_y = GRID_OFFSET[1] + y * CELL_SIZE + CELL_SIZE // 2
            
            # Draw path marker with increasing transparency for each step
            # Start with bright color and fade out
            alpha = max(50, 255 - i * 25)
            marker_color = (0, 255, 255, alpha)  # Cyan with transparency
            
            # Draw a path marker
            pygame.draw.circle(
                self.screen, 
                marker_color, 
                (screen_x, screen_y), 
                10
            )
            
            # Connect path with lines
            prev_x = GRID_OFFSET[0] + prev_pos[0] * CELL_SIZE + CELL_SIZE // 2
            prev_y = GRID_OFFSET[1] + prev_pos[1] * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.line(
                self.screen,
                (0, 255, 255, alpha),
                (prev_x, prev_y),
                (screen_x, screen_y),
                3
            )
                
            # Save current position for next line
            prev_pos = (x, y)

    def _draw_room(self, x: int, y: int):
        """Draw a single room and its contents."""
        try:
            room = self.grid.get_room(x, y)
            if room:
                # Calculate position
                room_x = GRID_OFFSET[0] + x * CELL_SIZE
                room_y = GRID_OFFSET[1] + y * CELL_SIZE

                # Draw room type (increase font size for better visibility)
                room_type_font = pygame.font.Font(None, 14)
                room_text = room_type_font.render(room['type'].value, True, BLACK)
                self.screen.blit(room_text, (room_x + 5, room_y + 5))

                # Draw room content
                if room['content'] == RoomContent.CLUE:
                    self.screen.blit(self.images['clue'],
                                   (room_x + (CELL_SIZE - (CELL_SIZE - 6))//2,
                                    room_y + (CELL_SIZE - (CELL_SIZE - 6))//2))
                elif room['content'] == RoomContent.SUSPECT:
                    # Use character image if available, otherwise use default suspect image
                    if room['suspect'] and room['suspect']['name'] in self.suspect_images:
                        suspect_image = self.suspect_images[room['suspect']['name']]
                        self.screen.blit(suspect_image,
                                      (room_x + (CELL_SIZE - (CELL_SIZE - 6))//2,
                                       room_y + (CELL_SIZE - (CELL_SIZE - 6))//2))
                    else:
                        self.screen.blit(self.images['suspect'],
                                      (room_x + (CELL_SIZE - (CELL_SIZE - 6))//2,
                                       room_y + (CELL_SIZE - (CELL_SIZE - 6))//2))

                # Highlight visited rooms
                if room['visited']:
                    pygame.draw.rect(self.screen, DARK_GRAY,
                                   (room_x + 2, room_y + 2,
                                    CELL_SIZE - 4, CELL_SIZE - 4), 2)
        except Exception as e:
            print(f"Error drawing room at ({x}, {y}): {e}")

    def _draw_sponge_pop(self):
        """Draw Sponge Pop at the current position."""
        try:
            det_x, det_y = self.detective.get_position()
            room_x = GRID_OFFSET[0] + det_x * CELL_SIZE
            room_y = GRID_OFFSET[1] + det_y * CELL_SIZE

            self.screen.blit(self.images['sponge_pop'],
                           (room_x + (CELL_SIZE - (CELL_SIZE - 6))//2,
                            room_y + (CELL_SIZE - (CELL_SIZE - 6))//2))
        except Exception as e:
            print(f"Error drawing Sponge Pop: {e}")

    def draw_panel(self):
        """Draw the side panel with game information."""
        try:
            panel_x = GRID_OFFSET[0] + GRID_SIZE * CELL_SIZE + 20

            # Draw panel background
            pygame.draw.rect(self.screen, GRAY,
                           (panel_x, GRID_OFFSET[1], PANEL_WIDTH, WINDOW_SIZE[1] - 2 * GRID_OFFSET[1]))

            # Draw panel border
            pygame.draw.rect(self.screen, BLACK,
                           (panel_x, GRID_OFFSET[1], PANEL_WIDTH, WINDOW_SIZE[1] - 2 * GRID_OFFSET[1]), 2)

            # Draw title
            title = self.title_font.render("Investigation Status", True, BLACK)
            self.screen.blit(title, (panel_x + 10, GRID_OFFSET[1] + 10))

            # Draw collected clues
            self._draw_clues_panel(panel_x)

            # Draw suspects
            self._draw_suspects_panel(panel_x)

            # Draw back button at the very bottom (using water-themed button)
            self.panel_back_btn = Button(panel_x + 75, WINDOW_SIZE[1] - 70, 150, 40, "Back to Menu",
                                       color=WATER_BLUE, hover_color=WATER_DARK)
            self.panel_back_btn.draw(self.screen, self.font)

            # Draw AI navigation status if active
            if hasattr(self, 'auto_path') and self.auto_path:
                # Draw "AI Navigating..." text
                auto_text = self.font.render("AI Navigating (BFS)...", True, BLACK)
                self.screen.blit(auto_text, (panel_x + (PANEL_WIDTH - self.font.size("AI Navigating (BFS)...")[0]) // 2, 515))

            # Draw message
            self._draw_message(panel_x)

        except Exception as e:
            print(f"Error drawing panel: {e}")

    def _draw_clues_panel(self, panel_x: int):
        """Draw the clues section of the panel."""
        try:
            y_offset = GRID_OFFSET[1] + 60
            clues_title = self.font.render("Collected Clues:", True, BLACK)
            self.screen.blit(clues_title, (panel_x + 10, y_offset))

            clues = self.detective.get_collected_clues()
            if not clues:
                y_offset += 30  # Increased spacing
                no_clues = self.font.render("No clues collected yet", True, DARK_GRAY)
                self.screen.blit(no_clues, (panel_x + 20, y_offset))
            else:
                for clue in clues:
                    y_offset += 30  # Increased spacing
                    # Wrap text if too long
                    words = clue.split()
                    line = ""
                    for word in words:
                        test_line = line + word + " "
                        # If line is too long, render it and start new line
                        if self.font.size(test_line)[0] > PANEL_WIDTH - 40:
                            clue_text = self.font.render(line, True, BLACK)
                            self.screen.blit(clue_text, (panel_x + 20, y_offset))
                            y_offset += 25
                            line = word + " "
                        else:
                            line = test_line
                    # Render the last line
                    if line:
                        clue_text = self.font.render(line, True, BLACK)
                        self.screen.blit(clue_text, (panel_x + 20, y_offset))
        except Exception as e:
            print(f"Error drawing clues panel: {e}")

    def _draw_suspects_panel(self, panel_x: int):
        """Draw the suspects section of the panel."""
        try:
            y_offset = GRID_OFFSET[1] + 220  # Adjust starting position
            suspects_title = self.font.render("Suspects:", True, BLACK)
            self.screen.blit(suspects_title, (panel_x + 10, y_offset))

            # Define all suspects for the panel
            all_suspects = [
                {"name": "Patrick Star"},
                {"name": "Sandy Cheeks"},
                {"name": "Squidward Tentacles"},
                {"name": "Mr. Krabs"},
                {"name": "Mrs. Puff"},
                {"name": "Plankton"}
            ]

            # Draw all suspects
            for suspect in all_suspects:
                y_offset += 30  # Increased spacing
                # Gray out eliminated suspects
                suspect_color = DARK_GRAY if suspect['name'] in self.detective.get_eliminated_suspects() else BLACK
                # Highlight selected suspect
                if suspect['name'] == self.selected_suspect:
                    # Draw highlight box for selected suspect
                    highlight_rect = pygame.Rect(panel_x + 15, y_offset - 2, PANEL_WIDTH - 30, 30)
                    pygame.draw.rect(self.screen, LIGHT_BLUE, highlight_rect, border_radius=5)

                suspect_text = self.font.render(f"• {suspect['name']}", True, suspect_color)
                self.screen.blit(suspect_text, (panel_x + 20, y_offset))

            # Add buttons if a suspect is selected 
            self.accuse_btn = None
            self.interrogate_btn = None
            self.auto_clue_button = None
            
            # Calculate the fixed position for buttons
            button_width = 280
            button_height = 45
            button_spacing = 10
            button_x = panel_x + (PANEL_WIDTH - button_width) // 2
            
            if self.selected_suspect:
                # Position of suspect-specific buttons 
                suspect_buttons_y = max(y_offset + 50, WINDOW_SIZE[1] - 320)
                
                # Add "Interrogate" button
                text = f"Interrogate {self.selected_suspect}"
                self.interrogate_btn = Button(button_x, suspect_buttons_y, button_width, button_height, text, 
                                        color=WATER_LIGHT, hover_color=WATER_BLUE)
                self.interrogate_btn.draw(self.screen, self.button_font)
                
                # Add "Accuse" button if player has 3+ clues
                if len(self.detective.get_collected_clues()) >= 3:
                    suspect_buttons_y += button_height + button_spacing
                    text = f"Accuse {self.selected_suspect}"
                    
                    # Create the accuse button
                    self.accuse_btn = Button(button_x, suspect_buttons_y, button_width, button_height, text, 
                                            color=WATER_BLUE, hover_color=WATER_DARK)
                    self.accuse_btn.draw(self.screen, self.button_font)  # Use button_font
            
            # Always add "Find Clue" button at a fixed position near the bottom
            find_clue_y = WINDOW_SIZE[1] - 150
            self.auto_clue_button = Button(button_x, find_clue_y, button_width, button_height, "Find Clue", 
                                        color=WATER_BLUE, hover_color=WATER_DARK)
            self.auto_clue_button.draw(self.screen, self.button_font)

        except Exception as e:
            print(f"Error drawing suspects panel: {e}")

    def _get_active_suspects(self) -> List[Dict]:
        """Get the list of active (non-eliminated) suspects."""
        suspects = []
        try:
            for i in range(self.grid.size):
                for j in range(self.grid.size):
                    suspect = self.grid.get_suspect(j, i)
                    if suspect and suspect['name'] not in self.detective.get_eliminated_suspects():
                        suspects.append(suspect)
        except Exception as e:
            print(f"Error getting active suspects: {e}")
        return suspects

    def _draw_message(self, panel_x: int):
        """Draw the current message if any."""
        if self.message and self.message_timer > 0:
            try:
                y_offset = WINDOW_SIZE[1] - 150

                # Wrap message text
                words = self.message.split()
                line = ""
                lines = []
                for word in words:
                    test_line = line + word + " "
                    # If line is too long, start new line
                    if self.font.size(test_line)[0] > PANEL_WIDTH - 20:
                        lines.append(line)
                        line = word + " "
                    else:
                        line = test_line
                if line:
                    lines.append(line)

                # Render each line
                for line in lines:
                    message_text = self.font.render(line, True, BLACK)
                    self.screen.blit(message_text, (panel_x + 10, y_offset))
                    y_offset += 20

                self.message_timer -= 1
            except Exception as e:
                print(f"Error drawing message: {e}")

    def show_message(self, message: str, duration: int = MESSAGE_DURATION):
        """Show a temporary message on the screen."""
        self.message = message
        self.message_timer = duration

    def get_clicked_cell(self, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Convert screen coordinates to grid coordinates."""
        try:
            x, y = pos
            if (GRID_OFFSET[0] <= x < GRID_OFFSET[0] + GRID_SIZE * CELL_SIZE and
                GRID_OFFSET[1] <= y < GRID_OFFSET[1] + GRID_SIZE * CELL_SIZE):
                grid_x = (x - GRID_OFFSET[0]) // CELL_SIZE
                grid_y = (y - GRID_OFFSET[1]) // CELL_SIZE
                return (grid_x, grid_y)
            return None
        except Exception as e:
            print(f"Error getting clicked cell: {e}")
            return None

    def handle_welcome_click(self, pos, event):
        """Handle clicks on the welcome screen."""
        for i, button in enumerate(self.welcome_buttons):
            if button.is_clicked(pos, event):
                if i == 0:  # Start Game
                    # Start transition to game screen
                    self.start_transition(GAME_SCREEN)
                    
                    # Switch to gameplay music
                    if self.sound_enabled:
                        try:
                            pygame.mixer.music.fadeout(300)
                            pygame.mixer.music.load(self.gameplay_music_path)
                            if not self.music_paused:
                                pygame.mixer.music.play(-1)
                            self.current_music = "gameplay"
                        except Exception as e:
                            print(f"Error switching music: {e}")
                elif i == 1:  # Story
                    self.start_transition(STORY_SCREEN)
                elif i == 2:  # Suspects
                    self.start_transition(SUSPECTS_SCREEN)
                return True
        return False

    def handle_story_click(self, pos, event):
        """Handle clicks on the story screen."""
        if self.back_button.is_clicked(pos, event):
            # Use transition instead of direct state change
            self.start_transition(WELCOME_SCREEN)
            
            # Simple music transition
            if self.sound_enabled:
                try:
                    self.current_music = "menu"
                    pygame.mixer.music.fadeout(300)
                    pygame.mixer.music.load(self.music_path)
                    if not self.music_paused:
                        pygame.mixer.music.play(-1)
                        self.music_playing = True
                except Exception as e:
                    print(f"Error switching music: {e}")
            return True
        return False

    def handle_suspects_click(self, pos, event):
        """Handle clicks on the suspects screen."""
        if self.back_button.is_clicked(pos, event):
            # Use transition instead of direct state change
            self.start_transition(WELCOME_SCREEN)
            
            # Simple music transition
            if self.sound_enabled:
                try:
                    self.current_music = "menu"
                    pygame.mixer.music.fadeout(300)
                    pygame.mixer.music.load(self.music_path)
                    if not self.music_paused:
                        pygame.mixer.music.play(-1)
                        self.music_playing = True
                except Exception as e:
                    print(f"Error switching music: {e}")
            return True
        return False

    def handle_game_click(self, pos, event):
        """Handle clicks in the game screen."""
        try:
            # Check if the back button was clicked
            panel_x = GRID_OFFSET[0] + GRID_SIZE * CELL_SIZE + 20
            
            # Use our panel_back_btn object instead of creating a new rect
            if hasattr(self, 'panel_back_btn') and self.panel_back_btn.is_clicked(pos, event):
                # Use transition instead of direct state change
                self.start_transition(WELCOME_SCREEN)
                
                # Fade out music for smooth transition
                if self.sound_enabled:
                    try:
                        self.current_music = "menu"
                        pygame.mixer.music.fadeout(500)
                        pygame.mixer.music.load(self.music_path)
                        if not self.music_paused:
                            pygame.mixer.music.play(-1)
                            self.music_playing = True
                    except Exception as e:
                        print(f"Error switching music: {e}")
                return True
                
            # Rest of the method unchanged
            # Check if the interrogate button was clicked
            if hasattr(self, 'interrogate_btn') and self.interrogate_btn and self.interrogate_btn.is_clicked(pos, event):
                if self.selected_suspect:
                    # Find the suspect in the grid
                    suspect_data = None
                    for i in range(self.grid.size):
                        for j in range(self.grid.size):
                            suspect = self.grid.get_suspect(j, i)
                            if suspect and suspect['name'] == self.selected_suspect:
                                suspect_data = suspect
                                break
                        if suspect_data:
                            break
                            
                    if suspect_data:
                        # Manually create interrogation data since detective may not be in the same room
                        is_guilty = hasattr(self.grid, 'guilty_suspect') and self.grid.guilty_suspect and \
                                  self.grid.guilty_suspect['name'] == suspect_data['name']
                        
                        suspect_data['interrogation'] = []
                        for i, question in enumerate(self.detective.interrogation_questions):
                            if is_guilty:
                                answer = self.detective.guilty_responses[i]
                            else:
                                answer = self.detective.innocent_responses[i]
                            
                            suspect_data['interrogation'].append({
                                'question': question,
                                'answer': answer
                            })
                            
                        # Show the interrogation dialog with this suspect
                        self.show_interrogation_dialog(suspect_data)
                return True
                
            # Check if the accuse button was clicked
            if hasattr(self, 'accuse_btn') and self.accuse_btn and self.accuse_btn.is_clicked(pos, event):
                if self.selected_suspect:
                    self.show_accusation_result(self.selected_suspect)
                return True
                
            # Check if a grid cell was clicked
            cell = self.get_clicked_cell(pos)
            if cell and event.type == pygame.MOUSEBUTTONDOWN:
                x, y = cell
                current_x, current_y = self.detective.get_position()

                # Debug information to help diagnose movement issues
                print(f"Clicked cell: ({x}, {y}), Current position: ({current_x}, {current_y})")
                print(f"Manhattan distance: {abs(x - current_x) + abs(y - current_y)}")

                # Check if clicked cell is adjacent to Sponge Pop
                if abs(x - current_x) + abs(y - current_y) == 1:
                    # Move Sponge Pop
                    direction = self._get_direction(current_x, current_y, x, y)
                    print(f"Moving {direction}")
                    if self.detective.move(direction):
                        print(f"Move successful!")
                        # Check for clue or suspect
                        room = self.grid.get_room(x, y)
                        if room['content'] == RoomContent.CLUE:
                            clue = self.detective.collect_clue()
                            if clue:
                                self.show_message(f"Collected clue: {clue}")
                        elif room['content'] == RoomContent.SUSPECT:
                            suspect = self.grid.get_suspect(x, y)
                            if suspect:
                                # Only display suspect traits summary, no automatic interrogation
                                # Check if logic_engine is available and has the method
                                try:
                                    trait_analysis = self.logic_engine.analyze_suspect_traits(suspect)
                                    self.show_message(trait_analysis)
                                except (AttributeError, TypeError) as e:
                                    # Fallback if logic_engine doesn't have this method or other error
                                    print(f"Could not analyze suspect traits: {e}")
                                    self.show_message(f"Found suspect: {suspect['name']}")
                                self.selected_suspect = suspect['name']
                    else:
                        print("Move failed!")
                else:
                    self.show_message("Can only move to adjacent rooms!")

            # Check if a suspect was clicked in the panel
            # Define all suspects for the panel
            all_suspects = [
                {"name": "Patrick Star"},
                {"name": "Sandy Cheeks"},
                {"name": "Squidward Tentacles"},
                {"name": "Mr. Krabs"},
                {"name": "Mrs. Puff"},
                {"name": "Plankton"}
            ]

            # Check for clicks on any suspect in the panel
            y_offset = GRID_OFFSET[1] + 220
            for suspect in all_suspects:
                y_offset += 30
                # Create a wider clickable area for each suspect
                suspect_rect = pygame.Rect(panel_x + 15, y_offset - 5, PANEL_WIDTH - 30, 30)
                if suspect_rect.collidepoint(pos) and event.type == pygame.MOUSEBUTTONDOWN:
                    # Don't allow selecting eliminated suspects
                    if suspect['name'] not in self.detective.get_eliminated_suspects():
                        self.selected_suspect = suspect['name']
                        self.show_message(f"Selected {suspect['name']}")
                        return True
                    else:
                        self.show_message(f"{suspect['name']} has been eliminated as a suspect.")
                        return True

            # Check AI pathfinding buttons
            if hasattr(self, 'auto_clue_button') and self.auto_clue_button.is_clicked(pos, event):
                self.start_auto_navigation(RoomContent.CLUE)
                return True
            
            return False
        except Exception as e:
            print(f"Error handling game click: {e}")
            self.show_message("An error occurred while processing your action")
            return False

    def _get_direction(self, current_x: int, current_y: int, target_x: int, target_y: int) -> str:
        """Get the direction to move from current position to target position."""
        if target_x > current_x:
            return 'right'
        elif target_x < current_x:
            return 'left'
        elif target_y > current_y:
            return 'down'
        else:
            return 'up'
            
    def update_buttons_hover(self, pos):
        """Update button hover states based on mouse position."""
        # Update sound button hover state
        self.sound_button.check_hover(pos)
        
        if self.current_state == WELCOME_SCREEN:
            for button in self.welcome_buttons:
                button.check_hover(pos)
        elif self.current_state in [STORY_SCREEN, SUSPECTS_SCREEN]:
            self.back_button.check_hover(pos)
        elif self.current_state == GAME_SCREEN:
            # Check hover for panel back button and game buttons
            if hasattr(self, 'panel_back_btn'):
                self.panel_back_btn.check_hover(pos)
            if hasattr(self, 'interrogate_btn') and self.interrogate_btn:
                self.interrogate_btn.check_hover(pos)
            if hasattr(self, 'accuse_btn') and self.accuse_btn:
                self.accuse_btn.check_hover(pos)
            if hasattr(self, 'auto_clue_button') and self.auto_clue_button:
                self.auto_clue_button.check_hover(pos)
                
    def handle_click(self, pos, event):
        """Handle mouse clicks based on current screen."""
        # First check if sound button was clicked
        if self.sound_button.is_clicked(pos, event):
            self.sound_enabled = self.sound_button.is_on
            if self.sound_enabled:
                # Resume or start playing appropriate music
                try:
                    # If music was previously paused, just unpause it
                    if self.music_paused:
                        pygame.mixer.music.unpause()
                        self.music_playing = True
                        self.music_paused = False
                        print("Music unpaused")
                    else:
                        # Start the appropriate music based on current screen
                        if self.current_state == GAME_SCREEN:
                            pygame.mixer.music.load(self.gameplay_music_path)
                            music_type = "gameplay"
                        else:
                            pygame.mixer.music.load(self.music_path)
                            music_type = "menu"
                            
                        pygame.mixer.music.play(-1)  # Loop indefinitely
                        self.music_playing = True
                        self.current_music = music_type
                        print(f"Started playing {music_type} music")
                except Exception as e:
                    print(f"Error enabling music: {e}")
            else:
                # Pause music when sound is disabled
                try:
                    if pygame.mixer.music.get_busy():
                        pygame.mixer.music.pause()
                        self.music_playing = False
                        self.music_paused = True
                        print("Music paused")
                except Exception as e:
                    print(f"Error pausing music: {e}")
            return True
            
        # Then handle regular screen-specific clicks
        if self.current_state == WELCOME_SCREEN:
            return self.handle_welcome_click(pos, event)
        elif self.current_state == STORY_SCREEN:
            return self.handle_story_click(pos, event)
        elif self.current_state == SUSPECTS_SCREEN:
            return self.handle_suspects_click(pos, event)
        elif self.current_state == GAME_SCREEN:
            return self.handle_game_click(pos, event)
        return False
        
    def draw_current_screen(self):
        """Draw the current screen based on game state."""
        if self.current_state == WELCOME_SCREEN:
            self.draw_welcome_screen()
        elif self.current_state == STORY_SCREEN:
            self.draw_story_screen()
        elif self.current_state == SUSPECTS_SCREEN:
            self.draw_suspects_screen()
        elif self.current_state == GAME_SCREEN:
            self.draw_game_screen()
        
        # Draw bubbles on all screens
        self.draw_bubbles()
        
        # Draw water reflection at the bottom of the screen
        self.draw_water_reflection()
        
    def show_accusation_result(self, suspect_name):
        """Show the result of accusing a suspect."""
        # Use the correct suspect information stored in the GUI object
        correct_suspect_name = self.correct_suspect['name'] if hasattr(self, 'correct_suspect') else None

        print(f"Accused: {suspect_name}, Correct: {correct_suspect_name}")

        if not correct_suspect_name:
            # If we still don't have the correct suspect, randomly determine if the accusation is correct
            # This is a fallback and should not normally happen
            import random
            is_correct = random.choice([True, False])
        else:
            is_correct = (suspect_name == correct_suspect_name)

        # Save current music state to restore later
        was_playing = self.music_playing
        current_track = self.current_music

        # Play sad sound if incorrect accusation and sound is enabled
        if not is_correct and self.sound_enabled:
            try:
                # If music is playing, pause it first
                if self.music_playing:
                    pygame.mixer.music.pause()
                
                # Play the sad sound effect
                pygame.mixer.music.load(self.sad_sound_path)
                pygame.mixer.music.play(0)  # Play once, no looping
                
                # Note: We'll restore the previous music after dialog closes
            except Exception as e:
                print(f"Error playing sad sound: {e}")
                # Continue with dialog even if sound fails

        # Create a dialog box with the result
        dialog_width, dialog_height = 400, 200
        dialog_x = (WINDOW_SIZE[0] - dialog_width) // 2
        dialog_y = (WINDOW_SIZE[1] - dialog_height) // 2

        dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)

        # Create a transparent overlay
        overlay = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))  # Semi-transparent black

        # Draw the dialog box
        running = True
        while running and not self.game_over:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN or event.type == pygame.KEYDOWN:
                    running = False
                    if is_correct:
                        self.game_over = True
                    else:
                        # Restore previous music if sound is enabled
                        if self.sound_enabled and was_playing:
                            try:
                                # Need to reload the previous music track
                                if current_track == "menu":
                                    pygame.mixer.music.load(self.music_path)
                                else:
                                    pygame.mixer.music.load(self.gameplay_music_path)
                                    
                                pygame.mixer.music.play(-1)  # Resume looping
                                self.music_playing = True
                                self.current_music = current_track
                            except Exception as e:
                                print(f"Error restoring music: {e}")

            # Draw the current game state in the background
            self.draw_current_screen()

            # Draw the overlay
            self.screen.blit(overlay, (0, 0))

            # Draw the dialog box
            pygame.draw.rect(self.screen, WHITE, dialog_rect)
            pygame.draw.rect(self.screen, BLACK, dialog_rect, 2)

            # Draw the result text
            if is_correct:
                title = self.title_font.render("Correct!", True, GREEN)
                text = [
                    f"You've solved the case!",
                    f"{suspect_name} was indeed the culprit.",
                    "Congratulations, great detective work!"
                ]
                text_color = BLACK
            else:
                title = self.title_font.render("Wrong!", True, RED)
                text = [
                    f"{suspect_name} is not the culprit.",
                    "The investigation continues...",
                    "Keep collecting clues."
                ]
                text_color = BLACK

            title_rect = title.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 40))
            self.screen.blit(title, title_rect)

            for i, line in enumerate(text):
                text_surface = self.font.render(line, True, text_color)
                text_rect = text_surface.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 80 + i * 25))
                self.screen.blit(text_surface, text_rect)

            # Draw continue instruction
            continue_text = self.font.render("Click to continue", True, DARK_GRAY)
            continue_rect = continue_text.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 160))
            self.screen.blit(continue_text, continue_rect)

            pygame.display.flip()

        return is_correct
    
    def run(self):
        """Run the game GUI."""
        print("Starting GUI main loop...")
        try:
            # Make sure correct_suspect is properly initialized
            if not hasattr(self, 'correct_suspect') or not self.correct_suspect:
                # Try to get the guilty suspect from the grid
                if hasattr(self.grid, 'guilty_suspect') and self.grid.guilty_suspect:
                    self.correct_suspect = self.grid.guilty_suspect
                    print(f"GUI: Using correct suspect: {self.correct_suspect['name']}")
                else:
                    # Fallback: pick a random suspect as guilty
                    import random
                    all_suspects = [
                        {"name": "Patrick Star"},
                        {"name": "Sandy Cheeks"},
                        {"name": "Squidward Tentacles"},
                        {"name": "Mr. Krabs"},
                        {"name": "Mrs. Puff"},
                        {"name": "Plankton"}
                    ]
                    self.correct_suspect = random.choice(all_suspects)
                    print(f"GUI: No guilty suspect set in grid, randomly selected: {self.correct_suspect['name']}")
            else:
                print(f"GUI: Using correct suspect: {self.correct_suspect['name']}")
                
            # Import modules needed for visual effects
            import random
            import math
            
            clock = pygame.time.Clock()
            running = True
            fps_target = 60  # Target FPS
            
            # Reset transition state at startup
            self.in_transition = False
            self.transition_frames = 0
            self.transition_bubbles = []  # Initialize empty list for transition bubbles

            while running and not self.game_over:
                frame_start_time = pygame.time.get_ticks()
                
                # Get mouse position for hover effects
                mouse_pos = pygame.mouse.get_pos()
                self.update_buttons_hover(mouse_pos)

                # Process events
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        print("Window close event received")
                        running = False
                        # Stop music when exiting
                        try:
                            pygame.mixer.music.stop()
                        except Exception as e:
                            print(f"Error stopping music: {e}")
                    elif event.type == pygame.MOUSEBUTTONDOWN:
                        # Only handle clicks if not in transition
                        if not self.in_transition:
                            result = self.handle_click(mouse_pos, event)
                            if result is True:
                                # Continue the game
                                pass
                            elif result:  # A suspect name was returned
                                return result
                    elif event.type == pygame.KEYDOWN:
                        # Only handle keyboard input if not in transition
                        if not self.in_transition:
                            if self.current_state == GAME_SCREEN:
                                # Handle keyboard movement
                                if event.key in [pygame.K_UP, pygame.K_w]:
                                    self.handle_keyboard_move('up')
                                elif event.key in [pygame.K_DOWN, pygame.K_s]:
                                    self.handle_keyboard_move('down')
                                elif event.key in [pygame.K_LEFT, pygame.K_a]:
                                    self.handle_keyboard_move('left')
                                elif event.key in [pygame.K_RIGHT, pygame.K_d]:
                                    self.handle_keyboard_move('right')

                            if event.key == pygame.K_ESCAPE:
                                print("Escape key pressed")
                                if self.current_state != WELCOME_SCREEN:
                                    # Start transition to welcome screen
                                    self.start_transition(WELCOME_SCREEN)
                                    
                                    # Switch to menu music when escaping
                                    if self.sound_enabled:
                                        try:
                                            pygame.mixer.music.fadeout(300)
                                            pygame.mixer.music.load(self.music_path)
                                            if not self.music_paused:
                                                pygame.mixer.music.play(-1)
                                            self.current_music = "menu"
                                        except Exception as e:
                                            print(f"Error switching to menu music: {e}")
                                    else:
                                        running = False
                                        # Stop music when exiting
                                        try:
                                            pygame.mixer.music.stop()
                                        except Exception as e:
                                            print(f"Error stopping music: {e}")

                # Drawing code - ensure clean rendering each frame
                try:
                    # Clear screen with background color
                    self.screen.fill(LIGHT_BLUE)
                    
                    # Draw current screen
                    self.draw_current_screen()
                    
                    # Always draw transition effect if active - must be drawn after 
                    # regular screen content but before display flip
                    if self.in_transition:
                        self.draw_transition()
                    
                    # Update display
                    pygame.display.flip()
                except Exception as e:
                    print(f"Error drawing screen: {e}")
                    import traceback
                    traceback.print_exc()

                # FPS control
                frame_time = pygame.time.get_ticks() - frame_start_time
                target_frame_time = 1000 // fps_target
                if frame_time < target_frame_time:
                    pygame.time.delay(target_frame_time - frame_time)
                
                clock.tick(fps_target)

                # Update visual effects
                self.update_visual_effects()
                
                # Update AI pathfinding (BFS) if active
                if self.current_state == GAME_SCREEN and hasattr(self, 'auto_path') and self.auto_path:
                    self.update_auto_navigation()

            print("GUI main loop ended")
            pygame.quit()
            return self.selected_suspect

        except Exception as e:
            print(f"Error in game loop: {e}")
            import traceback
            traceback.print_exc()
            pygame.quit()
            return None
    
    def handle_keyboard_move(self, direction: str):
        """Handle keyboard movement."""
        if self.current_state != GAME_SCREEN:
            return

        print(f"Keyboard move: {direction}")
        current_x, current_y = self.detective.get_position()

        if self.detective.move(direction):
            print(f"Move successful!")
            # Get new position after move
            new_x, new_y = self.detective.get_position()

            # Check for clue or suspect
            room = self.grid.get_room(new_x, new_y)
            if room['content'] == RoomContent.CLUE:
                clue = self.detective.collect_clue()
                if clue:
                    self.show_message(f"Collected clue: {clue}")
            elif room['content'] == RoomContent.SUSPECT:
                suspect = self.grid.get_suspect(new_x, new_y)
                if suspect:
                    # Only display suspect traits summary, no automatic interrogation
                    # Check if logic_engine is available and has the method
                    try:
                        trait_analysis = self.logic_engine.analyze_suspect_traits(suspect)
                        self.show_message(trait_analysis)
                    except (AttributeError, TypeError) as e:
                        # Fallback if logic_engine doesn't have this method or other error
                        print(f"Could not analyze suspect traits: {e}")
                        self.show_message(f"Found suspect: {suspect['name']}")
                    self.selected_suspect = suspect['name']
        else:
            print(f"Cannot move {direction}!")
            
    def start_transition(self, target_state):
        """Start a transition to another screen."""
        self.in_transition = True
        self.transition_frames = 0
        self.transition_target_state = target_state
        
        # Create transition bubbles for water effect
        self.transition_bubbles = []
        for _ in range(30):
            # Create proper Bubble objects instead of dictionaries
            new_bubble = Bubble(
                x=random.randint(0, WINDOW_SIZE[0]),
                y=WINDOW_SIZE[1] + random.randint(10, 50),
                size=random.randint(10, 40),  # Larger bubbles for transition
                speed=random.uniform(3.0, 7.0)  # Faster bubble rise
            )
            self.transition_bubbles.append(new_bubble)
        
        print(f"Starting transition to state {target_state}")

    def draw_transition(self):
        """Draw a clear underwater transition effect."""
        if not self.in_transition:
            return
        
        # Use a dedicated transition surface for all effects
        transition_surface = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        
        # Calculate transition phase (0 to 1)
        phase = min(1.0, self.transition_frames / FADE_DURATION)
        
        # Create a blue gradient background with varying alpha
        if self.transition_frames < FADE_DURATION / 2:
            # First half: Fade out with increasing blue overlay
            alpha = int(phase * 2 * 200)  # Max alpha 200
        else:
            # Second half: Fade in with decreasing blue overlay
            alpha = int((1 - (phase - 0.5) * 2) * 200)  # Max alpha 200
        
        # Apply blue water gradient from bottom to top
        for y in range(0, WINDOW_SIZE[1], 2):
            # More transparent at top, more opaque at bottom
            row_factor = y / WINDOW_SIZE[1]
            row_alpha = int(alpha * (0.4 + row_factor * 0.6))
            water_color = (64, 164, 223, row_alpha)  # Water blue
            pygame.draw.line(transition_surface, water_color, (0, y), (WINDOW_SIZE[0], y), 2)
        
        # Update and draw transition bubbles
        for bubble in self.transition_bubbles:
            bubble.update()
            bubble.draw(transition_surface)
        
        # Add some horizontal water ripple lines during transition
        num_ripples = 8
        ripple_spacing = WINDOW_SIZE[1] // num_ripples
        for i in range(num_ripples):
            y_pos = i * ripple_spacing
            amplitude = 5.0 * (1.0 - phase) if self.transition_frames < FADE_DURATION / 2 else 5.0 * phase
            
            points = []
            for x in range(0, WINDOW_SIZE[0], 10):
                wave = math.sin(x * 0.02 + self.transition_frames * 0.1 + i) * amplitude
                points.append((x, y_pos + wave))
            
            if len(points) > 1:
                # Draw white ripple with low alpha
                pygame.draw.lines(transition_surface, (255, 255, 255, 60), False, points, 2)
        
        # Apply the transition surface to the screen
        self.screen.blit(transition_surface, (0, 0))
        
        # Update transition state
        self.transition_frames += 1
        if self.transition_frames >= FADE_DURATION:
            self.in_transition = False
            self.current_state = self.transition_target_state
            self.transition_bubbles = []  # Clear bubbles when complete
            print(f"Transition complete, now in state {self.current_state}")
        
    def show_interrogation_dialog(self, suspect):
        """Show an interactive interrogation dialog with question buttons."""
        if not suspect or 'interrogation' not in suspect:
            return
            
        # Check if there are any questions to display
        if not suspect['interrogation'] or len(suspect['interrogation']) == 0:
            print("No interrogation questions found for this suspect!")
            return
            
        # Save current music state to restore later
        was_playing = self.music_playing
        current_track = self.current_music
        
        # Create a dialog box
        dialog_width, dialog_height = 580, 450
        dialog_x = (WINDOW_SIZE[0] - dialog_width) // 2
        dialog_y = (WINDOW_SIZE[1] - dialog_height) // 2
        
        dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)
        
        # Create a transparent overlay
        overlay = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))  # Semi-transparent black
        
        # Currently selected question index (None means no question selected yet)
        selected_question = None
        
        # Create question buttons
        question_buttons = []
        button_height = 40
        button_spacing = 10
        button_width = dialog_width - 80
        
        for i, qa in enumerate(suspect['interrogation']):
            # Create shortened question text for button (first 40 chars)
            short_q = qa['question'][:40] + "..." if len(qa['question']) > 40 else qa['question']
            
            # Create button position
            button_y = dialog_y + 120 + i * (button_height + button_spacing)
            button = Button(
                dialog_x + 40, 
                button_y, 
                button_width, 
                button_height, 
                short_q,
                color=WATER_LIGHT,
                hover_color=WATER_BLUE
            )
            question_buttons.append(button)
        
        # Close button at bottom
        close_button = Button(
            dialog_x + (dialog_width // 2) - 60,
            dialog_y + dialog_height - 60,
            120, 
            40, 
            "Close"
        )
        
        # Get suspect image if available
        suspect_image = None
        if suspect['name'] in self.suspect_images:
            suspect_image = self.suspect_images[suspect['name']]
            
        # Draw the dialog box
        running = True
        while running and not self.game_over:
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                # Handle mouse position for button hover effects
                mouse_pos = pygame.mouse.get_pos()
                for btn in question_buttons:
                    btn.check_hover(mouse_pos)
                close_button.check_hover(mouse_pos)
                
                # Handle button clicks
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # Check if any question button was clicked
                    for i, btn in enumerate(question_buttons):
                        if btn.is_clicked(mouse_pos, event):
                            selected_question = i
                    
                    # Check if close button was clicked
                    if close_button.is_clicked(mouse_pos, event):
                        running = False
            
            # Draw the current game state in the background
            self.draw_current_screen()
            
            # Draw the overlay
            self.screen.blit(overlay, (0, 0))
            
            # Draw the dialog box
            pygame.draw.rect(self.screen, WHITE, dialog_rect)
            pygame.draw.rect(self.screen, BLACK, dialog_rect, 2)
            
            # Draw the suspect name as title
            title = self.title_font.render(f"Interrogating {suspect['name']}", True, WATER_BLUE)
            title_rect = title.get_rect(center=(dialog_x + dialog_width // 2, dialog_y + 40))
            self.screen.blit(title, title_rect)
            
            # Draw detective avatar (SpongeBob)
            detective_size = 80
            detective_rect = pygame.Rect(dialog_x + 30, dialog_y + 50, detective_size, detective_size)
            
            # Use SpongeBob image for detective
            if hasattr(self, 'images') and 'sponge_pop' in self.images:
                self.screen.blit(self.images['sponge_pop'], detective_rect)
            else:
                pygame.draw.rect(self.screen, WATER_BLUE, detective_rect)
                pygame.draw.rect(self.screen, BLACK, detective_rect, 2)
            
            # Draw suspect avatar (use character image if available)
            suspect_rect = pygame.Rect(dialog_x + dialog_width - detective_size - 30, dialog_y + 50, detective_size, detective_size)
            if suspect_image:
                self.screen.blit(suspect_image, suspect_rect)
            else:
                pygame.draw.rect(self.screen, ORANGE, suspect_rect)
                pygame.draw.rect(self.screen, BLACK, suspect_rect, 2)
            
            # Draw question buttons
            for btn in question_buttons:
                btn.draw(self.screen, self.font)
            
            # Draw the close button
            close_button.draw(self.screen, self.font)
            
            # If a question is selected, show Q&A at the bottom
            if selected_question is not None and selected_question < len(suspect['interrogation']):
                qa = suspect['interrogation'][selected_question]
                
                # Create Q&A box
                qa_box = pygame.Rect(dialog_x + 40, dialog_y + 250, dialog_width - 80, 140)
                pygame.draw.rect(self.screen, LIGHTER_BLUE, qa_box)
                pygame.draw.rect(self.screen, WATER_DARK, qa_box, 2)
                
                # Draw question
                q_text = f"Q: {qa['question']}"
                question_text = self.wrap_text(q_text, self.font, dialog_width - 100)
                for i, line in enumerate(question_text):
                    text_surface = self.font.render(line, True, BLACK)
                    self.screen.blit(text_surface, (dialog_x + 50, dialog_y + 260 + i * 25))
                
                # Draw answer
                a_text = f"A: {qa['answer']}"
                answer_text = self.wrap_text(a_text, self.font, dialog_width - 100)
                answer_y = dialog_y + 260 + (len(question_text) * 25) + 10
                for i, line in enumerate(answer_text):
                    text_surface = self.font.render(line, True, DARK_GRAY)
                    self.screen.blit(text_surface, (dialog_x + 50, answer_y + i * 25))
            
            pygame.display.flip()
        
        return
        
    def wrap_text(self, text, font, max_width):
        """Wrap text to fit within a given width."""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            # Check if adding this word would exceed the max width
            if font.size(test_line)[0] < max_width:
                current_line.append(word)
            else:
                # Start a new line with this word
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # If a single word is too long, just add it anyway
                    lines.append(word)
                    current_line = []
        
        # Add the last line
        if current_line:
            lines.append(' '.join(current_line))
            
        return lines
    
    def start_auto_navigation(self, target_content):
        """Start AI pathfinding to a target using the detective's BFS algorithm."""
        # Only allow navigation to clues per project requirements
        if target_content != RoomContent.CLUE:
            self.show_message("AI detective can only search for clues.")
            return
            
        path = self.detective.auto_navigate(target_content)
        if path:
            self.auto_path = self.detective.follow_path(path)
            self.show_message(f"Using BFS to find the nearest clue...")
        else:
            self.show_message(f"No clues found with BFS.")
    
    def update_auto_navigation(self):
        """Update AI pathfinding movement if active."""
        if self.auto_path and pygame.time.get_ticks() - self.auto_move_timer > 500:  # Move every 500ms
            direction = self.auto_path.pop(0)
            self.handle_keyboard_move(direction)
            self.auto_move_timer = pygame.time.get_ticks()
            
            if not self.auto_path:
                self.show_message("Destination reached!")
                
                # Check if we've reached a clue and collect it if present
                current_x, current_y = self.detective.get_position()
                room = self.grid.get_room(current_x, current_y)
                if room and room['content'] == RoomContent.CLUE:
                    clue = self.detective.collect_clue()
                    if clue:
                        self.show_message(f"Collected clue: {clue}")
                        
                # Draw visual feedback that we've reached the destination
                self._highlight_current_position()
    
    def _highlight_current_position(self):
        """Highlight the current position with a visual effect when reaching a destination."""
        try:
            current_x, current_y = self.detective.get_position()
            
            # Create highlight animation
            highlight_duration = 30  # frames (about 0.5 seconds at 60 FPS)
            highlight_radius = 20
            highlight_color = (255, 255, 0, 180)  # Yellow with transparency
            
            # Run animation in the next few frames
            for frame in range(highlight_duration):
                # Calculate screen position
                screen_x = GRID_OFFSET[0] + current_x * CELL_SIZE + CELL_SIZE // 2
                screen_y = GRID_OFFSET[1] + current_y * CELL_SIZE + CELL_SIZE // 2
                
                # Calculate expanding/contracting circle
                if frame < highlight_duration // 2:
                    # Expand
                    radius = highlight_radius * (frame / (highlight_duration // 2))
                    alpha = 180 * (frame / (highlight_duration // 2))
                else:
                    # Contract
                    radius = highlight_radius * (1 - (frame - highlight_duration // 2) / (highlight_duration // 2))
                    alpha = 180 * (1 - (frame - highlight_duration // 2) / (highlight_duration // 2))
                
                # This will be drawn in the next draw cycle
                self.highlight_effect = {
                    'pos': (screen_x, screen_y),
                    'radius': radius,
                    'color': (highlight_color[0], highlight_color[1], highlight_color[2], int(alpha)),
                    'frame': frame,
                    'max_frames': highlight_duration
                }
                
                # Let the regular draw cycle handle it
                return
                
        except Exception as e:
            print(f"Error highlighting position: {e}")
            # Continue without highlight if there's an error