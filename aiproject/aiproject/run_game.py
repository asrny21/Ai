# Suppress Pygame welcome message - must be before any pygame imports
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import sys
import argparse

def main():
    """
    Main function to run the Detective game.
    This launcher ensures the Pygame welcome message is suppressed.
    """
    parser = argparse.ArgumentParser(description='AI Detective Game')
    parser.add_argument('--gui', action='store_true', help='Run the game in GUI mode')
    args = parser.parse_args()
    
    # Import main module after setting environment variable
    from main import Game
    
    print(f"Starting game in {'GUI' if args.gui else 'terminal'} mode with BFS pathfinding...")
    
    try:
        game = Game(use_gui=args.gui)
        print("Game initialized successfully")
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
