# Suppress Pygame welcome message - must be before any pygame imports
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

import random
import argparse
from colorama import init, Fore, Style
from grid import Grid, RoomContent
from detective import Detective
from logic import LogicEngine
from gui import GameGUI

# Initialize colorama for colored terminal output
init()

class Game:
    def __init__(self, use_gui: bool = False):
        self.grid = Grid()
        self.detective = Detective(self.grid)
        self.logic_engine = LogicEngine()
        self.game_over = False
        self.correct_suspect = None
        self.use_gui = use_gui
        self.initialize_game()

    def initialize_game(self):
        """Initialize the game by selecting a random guilty suspect."""
        # Find all suspects in the grid
        suspects = []
        for i in range(self.grid.size):
            for j in range(self.grid.size):
                suspect = self.grid.get_suspect(i, j)
                if suspect:
                    suspects.append(suspect)

        # Select a random suspect as the guilty one
        self.correct_suspect = random.choice(suspects)

        # Set the guilty suspect in the grid so clues can be related to them
        self.grid.set_guilty_suspect(self.correct_suspect)
        print(f"Debug: Guilty suspect is {self.correct_suspect['name']}")

        if not self.use_gui:
            print(f"{Fore.YELLOW}Welcome to Detective Game!{Style.RESET_ALL}")
            print("A crime has been committed, and you must solve the case!")
            print("Navigate the grid, collect clues, and use your deductive reasoning to catch the culprit.")
            print(f"\nYou're using the Breadth-First Search algorithm for navigation.")
            print("\nCommands:")
            print("  move [up/down/left/right] - Move in a direction")
            print("  auto [clue/suspect] - Use BFS algorithm to find the nearest clue or suspect")
            print("  look - Examine the current location")
            print("  collect - Collect a clue")
            print("  interrogate - Question a suspect")
            print("  accuse [suspect_name] - Make an accusation")
            print("  status - Show investigation status")
            print("  quit - Exit the game")
            print("\nGood luck, detective!")

    def clear_screen(self):
        """Clear the terminal screen."""
        if not self.use_gui:
            os.system('cls' if os.name == 'nt' else 'clear')

    def display_room(self):
        """Display information about the current room."""
        if not self.use_gui:
            room_info = self.detective.look()
            print(f"\n{Fore.CYAN}Current Location: {room_info['type']}{Style.RESET_ALL}")

            if room_info['content'] == RoomContent.CLUE.value:
                print(f"{Fore.YELLOW}There's a clue here!{Style.RESET_ALL}")
            elif room_info['content'] == RoomContent.SUSPECT.value:
                print(f"{Fore.RED}There's a suspect here!{Style.RESET_ALL}")

    def handle_move(self, direction: str):
        """Handle the move command."""
        if self.detective.move(direction):
            if not self.use_gui:
                print(f"\n{Fore.GREEN}Moved {direction.lower()}.{Style.RESET_ALL}")
                self.display_room()
        elif not self.use_gui:
            print(f"\n{Fore.RED}Can't move {direction.lower()} - that's a wall!{Style.RESET_ALL}")

    def handle_auto_navigate(self, target_type: str):
        """Handle auto-navigation using the selected algorithm."""
        if target_type.lower() == "clue":
            target_content = RoomContent.CLUE
            target_name = "clue"
        elif target_type.lower() == "suspect":
            target_content = RoomContent.SUSPECT
            target_name = "suspect"
        else:
            print(f"\n{Fore.RED}Invalid target type. Use 'clue' or 'suspect'.{Style.RESET_ALL}")
            return

        if not self.use_gui:
            print(f"\n{Fore.CYAN}Using BFS to find the nearest {target_name}...{Style.RESET_ALL}")

        path = self.detective.auto_navigate(target_content)
        if path:
            moves = self.detective.follow_path(path)
            if not self.use_gui:
                print(f"{Fore.GREEN}Found path to {target_name} ({len(moves)} moves)!{Style.RESET_ALL}")

                for direction in moves:
                    input(f"Press Enter to move {direction}...")
                    self.handle_move(direction)
        else:
            if not self.use_gui:
                print(f"\n{Fore.YELLOW}No {target_name} found with BFS.{Style.RESET_ALL}")

    def handle_look(self):
        """Handle the look command."""
        if not self.use_gui:
            self.display_room()

    def handle_collect(self):
        """Handle the collect command."""
        clue = self.detective.collect_clue()
        if not self.use_gui:
            if clue:
                print(f"\n{Fore.GREEN}Collected clue: {clue}{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.YELLOW}No clue here to collect.{Style.RESET_ALL}")

    def handle_interrogate(self):
        """Handle the interrogate command."""
        suspect = self.detective.interrogate()
        if not self.use_gui:
            if suspect:
                print(f"\n{Fore.GREEN}Interrogating {suspect['name']}...{Style.RESET_ALL}")
                for qa in suspect['interrogation']:
                    print(f"\n{Fore.CYAN}You: {qa['question']}{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}{suspect['name']}: {qa['answer']}{Style.RESET_ALL}")
                
                # Use logic engine to analyze interrogation
                analysis = self.logic_engine.analyze_suspect_traits(suspect)
                print(f"\n{Fore.MAGENTA}Detective's Notes:{Style.RESET_ALL}")
                print(analysis)
            else:
                print(f"\n{Fore.YELLOW}No suspect here to interrogate.{Style.RESET_ALL}")

    def handle_accuse(self, suspect_name: str):
        """Handle the accuse command."""
        if not self.use_gui:
            # Check if we have enough clues
            if len(self.detective.get_collected_clues()) < 3:
                print(f"\n{Fore.RED}You need to collect at least 3 clues before making an accusation.{Style.RESET_ALL}")
                return

            # Check if suspect exists
            suspect_found = False
            for i in range(self.grid.size):
                for j in range(self.grid.size):
                    suspect = self.grid.get_suspect(i, j)
                    if suspect and suspect['name'].lower() == suspect_name.lower():
                        suspect_found = True
                        is_correct = suspect['name'] == self.correct_suspect['name']
                        
                        print(f"\n{Fore.CYAN}You have accused {suspect['name']}!{Style.RESET_ALL}")
                        
                        if is_correct:
                            print(f"\n{Fore.GREEN}CONGRATULATIONS! You've caught the culprit!{Style.RESET_ALL}")
                            print(f"It was indeed {suspect['name']} all along.")
                        else:
                            print(f"\n{Fore.RED}WRONG! {suspect['name']} is not the culprit.{Style.RESET_ALL}")
                            print(f"The real culprit is still at large!")
                        
                        self.game_over = True
                        break
                if suspect_found:
                    break
            
            if not suspect_found:
                print(f"\n{Fore.YELLOW}There's no suspect named '{suspect_name}'.{Style.RESET_ALL}")

    def handle_status(self):
        """Handle the status command."""
        if not self.use_gui:
            # Get all suspects from the grid
            suspects = []
            for i in range(self.grid.size):
                for j in range(self.grid.size):
                    suspect = self.grid.get_suspect(i, j)
                    if suspect and suspect['name'] not in self.detective.get_eliminated_suspects():
                        suspects.append(suspect)

            print("\n" + self.logic_engine.get_deduction_summary(
                self.detective.get_collected_clues(),
                suspects
            ))

    def run_terminal(self):
        """Run the game in terminal mode."""
        while not self.game_over:
            try:
                command = input("\nWhat would you like to do? ").strip().lower()

                if command.startswith("move "):
                    direction = command[5:].strip()
                    self.handle_move(direction)
                elif command.startswith("auto "):
                    target_type = command[5:].strip()
                    self.handle_auto_navigate(target_type)
                elif command == "look":
                    self.handle_look()
                elif command == "collect":
                    self.handle_collect()
                elif command == "interrogate":
                    self.handle_interrogate()
                elif command.startswith("accuse "):
                    suspect_name = command[7:].strip()
                    self.handle_accuse(suspect_name)
                elif command == "status":
                    self.handle_status()
                elif command == "quit":
                    print(f"\n{Fore.YELLOW}Thanks for playing!{Style.RESET_ALL}")
                    break
                else:
                    print(f"\n{Fore.RED}Unknown command. Type 'help' for a list of commands.{Style.RESET_ALL}")
            except Exception as e:
                print(f"Error: {e}")

    def run(self):
        """Run the game in GUI or terminal mode."""
        if self.use_gui:
            # Create and run the GUI
            gui = GameGUI(self.grid, self.detective, self.logic_engine)
            gui.run()
        else:
            # Run in terminal mode
            self.run_terminal()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Detective Game')
    parser.add_argument('--gui', action='store_true', help='Run in GUI mode (default: terminal mode)')
    args = parser.parse_args()
    
    game = Game(use_gui=args.gui)
    game.run()