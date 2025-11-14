#!/usr/bin/env python3
import pygame
import random
import sys
import time
import json
import argparse
import math
import os
from typing import List, Dict, Optional, Any

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 800
BOARD_SIZE = 700  # Actual game board size
BORDER_SIZE = 50  # Border around the board
GRID_SIZE = 10
SQUARE_SIZE = BOARD_SIZE // GRID_SIZE
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BORDER_COLOR = (50, 50, 50)
PLAYER_COLORS = [RED, BLUE, GREEN, YELLOW]
FONT = pygame.font.SysFont("Arial", 20)
TITLE_FONT = pygame.font.SysFont("Arial", 36)
DICE_FONT = pygame.font.SysFont("Arial", 40)

# Set up the window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Configurable Snakes and Ladders")

# Constants for auto-play
AUTO_PLAY_DELAY = 1.0  # Time in seconds between automatic dice rolls

class ConfigurableBoard:
    def __init__(self, config: Dict[str, Any]):
        """Initialize board with configuration"""
        # Load snakes and ladders from config
        self.snakes = {int(k): int(v) for k, v in config.get('snakes', {}).items()}
        self.ladders = {int(k): int(v) for k, v in config.get('ladders', {}).items()}
        
        # Load dice configuration
        dice_config = config.get('dice', {'min': 1, 'max': 6})
        
        #...... new changes here ...........
        
        self.dice_dist = config.get('dice', {'values': [1,2,3,4,5,6], 'weights':[1,1,1,1,1,1]})
        # ...................................
        self.dice_min = int(dice_config.get('min', 1))
        self.dice_max = int(dice_config.get('max', 6))
        
        # Generate board positions
        self.positions = {}
        
        # Map 1-100 board positions to (x, y) coordinates
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                # For even rows (0, 2, 4...) go left to right
                # For odd rows (1, 3, 5...) go right to left
                if i % 2 == 0:
                    position_number = (GRID_SIZE - i - 1) * GRID_SIZE + j + 1
                else:
                    position_number = (GRID_SIZE - i) * GRID_SIZE - j
                
                self.positions[position_number] = (j * SQUARE_SIZE + BORDER_SIZE, i * SQUARE_SIZE + BORDER_SIZE)
    
    def roll_dice(self) -> int:
        """Roll dice based on configuration"""
        return random.choices(self.dice_dist['values'], weights = self.dice_dist['weights'], k = 1)[0]
        #return random.randint(self.dice_min, self.dice_max)
    
    def draw_arrow(self, screen, position, direction):
        """Draw subtle direction arrows on the board"""
        x, y = position
        arrow_size = SQUARE_SIZE // 10
        arrow_color = (100, 100, 100, 100)  # Subtle gray
        
        if direction == "right":
            points = [
                (x - arrow_size, y - arrow_size // 2),
                (x, y),
                (x - arrow_size, y + arrow_size // 2)
            ]
        elif direction == "left":
            points = [
                (x + arrow_size, y - arrow_size // 2),
                (x, y),
                (x + arrow_size, y + arrow_size // 2)
            ]
        elif direction == "up":
            points = [
                (x - arrow_size // 2, y + arrow_size),
                (x, y),
                (x + arrow_size // 2, y + arrow_size)
            ]
        
        # Draw the arrow
        pygame.draw.polygon(screen, arrow_color, points)
    
    def draw(self, screen):
        # Draw the border
        pygame.draw.rect(screen, BORDER_COLOR, 
                         (0, 0, WIDTH, HEIGHT))
        
        # Draw the game board background
        pygame.draw.rect(screen, WHITE, 
                         (BORDER_SIZE, BORDER_SIZE, 
                          BOARD_SIZE, BOARD_SIZE))
        
        # Draw the board grid
        for i in range(GRID_SIZE):
            for j in range(GRID_SIZE):
                # Alternate colors for the squares
                if (i + j) % 2 == 0:
                    color = (200, 200, 200)
                else:
                    color = (240, 240, 240)
                
                pygame.draw.rect(screen, color, 
                                (j * SQUARE_SIZE + BORDER_SIZE, 
                                 i * SQUARE_SIZE + BORDER_SIZE, 
                                 SQUARE_SIZE, SQUARE_SIZE))
                
                # For even rows (0, 2, 4...) go left to right
                # For odd rows (1, 3, 5...) go right to left
                if i % 2 == 0:
                    number = (GRID_SIZE - i - 1) * GRID_SIZE + j + 1
                    # Draw right arrow for even rows (except at the end of row)
                    if j < GRID_SIZE - 1:
                        self.draw_arrow(screen, (j * SQUARE_SIZE + SQUARE_SIZE * 3/4 + BORDER_SIZE, 
                                                i * SQUARE_SIZE + SQUARE_SIZE // 2 + BORDER_SIZE), "right")
                else:
                    number = (GRID_SIZE - i) * GRID_SIZE - j
                    # Draw left arrow for odd rows (except at the start of row)
                    if j > 0:
                        self.draw_arrow(screen, (j * SQUARE_SIZE + SQUARE_SIZE * 1/4 + BORDER_SIZE, 
                                                i * SQUARE_SIZE + SQUARE_SIZE // 2 + BORDER_SIZE), "left")
                
                # Draw number in each square
                number_text = FONT.render(str(number), True, BLACK)
                screen.blit(number_text, (j * SQUARE_SIZE + BORDER_SIZE + 5, 
                                         i * SQUARE_SIZE + BORDER_SIZE + 5))
                
                # Draw up arrow at the end of each row (except for the top row)
                if (i % 2 == 0 and j == GRID_SIZE - 1) or (i % 2 == 1 and j == 0):
                    if i > 0:  # No up arrow needed for the top row
                        self.draw_arrow(screen, (j * SQUARE_SIZE + SQUARE_SIZE // 2 + BORDER_SIZE, 
                                                i * SQUARE_SIZE + SQUARE_SIZE * 1/4 + BORDER_SIZE), "up")
        
        # Add special tile markings for start and finish
        start_pos = self.positions[1]
        pygame.draw.rect(screen, (150, 255, 150), 
                        (start_pos[0], start_pos[1], SQUARE_SIZE, SQUARE_SIZE))
        start_text = FONT.render("START", True, (0, 100, 0))
        screen.blit(start_text, (start_pos[0] + SQUARE_SIZE//2 - start_text.get_width()//2, 
                               start_pos[1] + SQUARE_SIZE//2 - start_text.get_height()//2))
        
        # Draw checkered flag for finish
        finish_pos = self.positions[100]
        pygame.draw.rect(screen, (240, 240, 240), 
                        (finish_pos[0], finish_pos[1], SQUARE_SIZE, SQUARE_SIZE))
        
        # Create checkered pattern
        checker_size = SQUARE_SIZE // 4
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    pygame.draw.rect(screen, BLACK, 
                                    (finish_pos[0] + i * checker_size, 
                                     finish_pos[1] + j * checker_size, 
                                     checker_size, checker_size))
        
        # Draw snakes
        for start, end in self.snakes.items():
            if start in self.positions and end in self.positions:
                start_pos = self.positions[start]
                end_pos = self.positions[end]
                
                # Draw a simple straight snake line
                pygame.draw.line(screen, PURPLE, 
                                (start_pos[0] + SQUARE_SIZE // 2, start_pos[1] + SQUARE_SIZE // 2),
                                (end_pos[0] + SQUARE_SIZE // 2, end_pos[1] + SQUARE_SIZE // 2), 5)
                
                # Draw snake head
                pygame.draw.circle(screen, PURPLE, (start_pos[0] + SQUARE_SIZE // 2, start_pos[1] + SQUARE_SIZE // 2), 10)
                
                # Draw snake eyes
                pygame.draw.circle(screen, WHITE, (start_pos[0] + SQUARE_SIZE // 2 - 3, start_pos[1] + SQUARE_SIZE // 2 - 3), 2)
                pygame.draw.circle(screen, WHITE, (start_pos[0] + SQUARE_SIZE // 2 + 3, start_pos[1] + SQUARE_SIZE // 2 - 3), 2)
        
        # Draw ladders
        for start, end in self.ladders.items():
            if start in self.positions and end in self.positions:
                start_pos = self.positions[start]
                end_pos = self.positions[end]
                
                # Draw two vertical lines for ladder sides
                offset = 8
                pygame.draw.line(screen, ORANGE, 
                                (start_pos[0] + SQUARE_SIZE // 2 - offset, start_pos[1] + SQUARE_SIZE // 2),
                                (end_pos[0] + SQUARE_SIZE // 2 - offset, end_pos[1] + SQUARE_SIZE // 2), 3)
                pygame.draw.line(screen, ORANGE, 
                                (start_pos[0] + SQUARE_SIZE // 2 + offset, start_pos[1] + SQUARE_SIZE // 2),
                                (end_pos[0] + SQUARE_SIZE // 2 + offset, end_pos[1] + SQUARE_SIZE // 2), 3)
                
                # Draw ladder rungs
                dist_x = end_pos[0] - start_pos[0]
                dist_y = end_pos[1] - start_pos[1]
                distance = ((dist_x ** 2) + (dist_y ** 2)) ** 0.5
                steps = int(distance / 20)  # One rung every 20 pixels
                
                if steps > 0:
                    for i in range(0, steps + 1):
                        t = i / steps
                        rung_x = start_pos[0] + dist_x * t + SQUARE_SIZE // 2
                        rung_y = start_pos[1] + dist_y * t + SQUARE_SIZE // 2
                        
                        # Calculate perpendicular direction for rungs
                        if dist_x == 0:
                            # Vertical ladder
                            rung_pos_1 = (int(rung_x - offset), int(rung_y))
                            rung_pos_2 = (int(rung_x + offset), int(rung_y))
                        else:
                            # Angled ladder - calculate perpendicular
                            slope = dist_y / dist_x if dist_x != 0 else float('inf')
                            perp_slope = -1 / slope if slope != 0 else 0
                            angle = math.atan(perp_slope)
                            rung_pos_1 = (int(rung_x - offset * math.cos(angle)), int(rung_y - offset * math.sin(angle)))
                            rung_pos_2 = (int(rung_x + offset * math.cos(angle)), int(rung_y + offset * math.sin(angle)))
                        
                        pygame.draw.line(screen, ORANGE, rung_pos_1, rung_pos_2, 2)


class Player:
    def __init__(self, id, color):
        self.id = id
        self.position = 1  # Start on position 1 (first square)
        self.color = color
        self.animation_path = []  # Stores positions for animation
        self.is_animating = False
        self.animation_speed = 10  # Animation speed (lower is faster)
        self.animation_progress = 0
        self.history = []  # Track position history for analysis
    
    def move(self, steps, board):
        # Store the original position for animation
        start_pos = self.position
        
        # Add the current position to the animation path
        self.animation_path = [start_pos]
        
        # Add current position to history
        self.history.append(start_pos)
        
        # Check if the move would exceed 100
        if self.position + steps > 100:
            # Add intermediate positions up to 100
            for i in range(1, 100 - start_pos + 1):
                self.animation_path.append(start_pos + i)
            
            # Set position to 100 (win)
            self.position = 100
        else:
            # Add intermediate positions for regular movement
            for i in range(1, steps + 1):
                self.animation_path.append(start_pos + i)
            
            # Update the actual position
            self.position = start_pos + steps
            
            # Check if landed on a snake or ladder
            if self.position in board.snakes:
                # Add snake position to animation path
                self.animation_path.append(self.position)
                self.position = board.snakes[self.position]
                # Add destination to animation path
                self.animation_path.append(self.position)
            elif self.position in board.ladders:
                # Add ladder position to animation path
                self.animation_path.append(self.position)
                self.position = board.ladders[self.position]
                # Add destination to animation path
                self.animation_path.append(self.position)
        
        # Start animation if there's a path
        if self.animation_path:
            self.is_animating = True
            self.animation_progress = 0
        
        return True
    
    def update_animation(self):
        if self.is_animating:
            self.animation_progress += 1
            # Check if animation is complete
            if self.animation_progress >= len(self.animation_path) * self.animation_speed:
                self.is_animating = False
                self.animation_path = []
    
    def draw(self, screen, board):
        if self.is_animating and self.animation_path:
            # Calculate current animation position
            path_index = min(self.animation_progress // self.animation_speed, len(self.animation_path) - 1)
            anim_position = self.animation_path[path_index]
            
            # If transitioning between positions, interpolate
            if path_index + 1 < len(self.animation_path) and self.animation_progress % self.animation_speed != 0:
                next_position = self.animation_path[path_index + 1]
                progress_within_step = (self.animation_progress % self.animation_speed) / self.animation_speed
                
                # Get screen coordinates for current and next position
                current_coords = board.positions[anim_position]
                next_coords = board.positions[next_position]
                
                # Interpolate between the two positions
                x = current_coords[0] + (next_coords[0] - current_coords[0]) * progress_within_step
                y = current_coords[1] + (next_coords[1] - current_coords[1]) * progress_within_step
                
                # Draw player at interpolated position
                offset = 10 * (self.id % 2)
                pygame.draw.circle(screen, self.color, 
                                (int(x + SQUARE_SIZE // 2 + offset), 
                                int(y + SQUARE_SIZE // 2 + offset)), 
                                15)
            else:
                # Draw at exact position if not interpolating
                pos = board.positions[anim_position]
                offset = 10 * (self.id % 2)
                pygame.draw.circle(screen, self.color, 
                                (pos[0] + SQUARE_SIZE // 2 + offset, 
                                pos[1] + SQUARE_SIZE // 2 + offset), 
                                15)
        elif self.position > 0 and self.position <= 100:
            # Draw at current position when not animating
            pos = board.positions[self.position]
            offset = 10 * (self.id % 2)
            pygame.draw.circle(screen, self.color, 
                              (pos[0] + SQUARE_SIZE // 2 + offset, 
                               pos[1] + SQUARE_SIZE // 2 + offset), 
                              15)


class ConfigurableGame:
    def __init__(self, config_file=None):
        # Define path to config directory
        self.config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
        
        # Load configuration
        self.config = self.load_config(config_file)
        
        # Create board with configuration
        self.board = ConfigurableBoard(self.config)
        
        # Get number of players from config
        num_players = self.config.get('players', 2)
        
        # Initialize players
        self.players = [Player(i, PLAYER_COLORS[i % len(PLAYER_COLORS)]) for i in range(num_players)]
        self.current_player = 0
        self.num_players = num_players
        
        # Game state
        self.dice_value = 0
        self.game_over = False
        self.winner = None
        self.dice_rolling = False
        self.roll_start_time = 0
        self.moved = False
        self.turn_pending = False
        self.turn_count = 0
        self.history = []
        self.position_history = []
        
        # Auto-play timing
        self.last_auto_roll_time = 0
        
        # Update window title with configuration info
        config_name = os.path.basename(config_file) if config_file else 'Default'
        pygame.display.set_caption(f"Configurable Snakes and Ladders - {config_name}")
    
    def load_config(self, config_file):
        """Load game configuration from file or use defaults"""
        default_config = {
            "snakes": {
                "16": 6,
                "47": 26,
                "49": 11,
                "56": 53,
                "62": 19,
                "64": 60,
                "87": 24,
                "93": 73,
                "95": 75,
                "98": 78
            },
            "ladders": {
                "1": 38,
                "4": 14,
                "9": 31,
                "21": 42,
                "28": 84,
                "36": 44,
                "51": 67,
                "71": 91,
                "80": 100
            },
            "dice": {
                "min": 1,
                "max": 6
            },
            "players": 2
        }

        if config_file:
            # Check if config_file is a relative path or just a filename
            if not os.path.isabs(config_file):
                # First check in the config directory
                config_path = os.path.join(self.config_dir, os.path.basename(config_file))
                if not os.path.exists(config_path):
                    # Fallback to the specified path
                    config_path = config_file
            else:
                config_path = config_file
            
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                print(f"Loaded configuration from {config_path}")
                # Store the config file path for restart
                self.config_file = config_path
                return config
            except Exception as e:
                print(f"Error loading configuration file: {e}")
                print("Using default configuration")
        
        return default_config
    
    def roll_dice(self):
        if not self.dice_rolling:
            self.dice_rolling = True
            self.roll_start_time = time.time()
    
    def update_dice(self):
        # Update all player animations first
        for player in self.players:
            player.update_animation()
        
        # First check if we need to change turns (after animation completes)
        if not self.dice_rolling and not any(player.is_animating for player in self.players) and not self.game_over:
            # Mark turn as pending if we just finished a move
            if self.moved:
                self.turn_pending = True
                self.moved = False
            
            # Next player's turn - only change after animation finishes
            if self.turn_pending:
                self.current_player = (self.current_player + 1) % self.num_players
                self.turn_pending = False
                print(f"Turn changed to Player {self.current_player + 1}")
        
        # Auto roll dice if not currently rolling, not animating, and enough time has passed
        current_time = time.time()
        if not self.dice_rolling and not any(player.is_animating for player in self.players) and not self.game_over and not self.turn_pending and current_time - self.last_auto_roll_time >= AUTO_PLAY_DELAY:
            print(f"Player {self.current_player + 1} rolling...")
            self.roll_dice()
            self.last_auto_roll_time = current_time
        
        if self.dice_rolling:
            # Roll the dice for a brief moment with changing values
            if time.time() - self.roll_start_time < 0.5:
                # Show random values during animation
                self.dice_value = self.board.roll_dice()
            else:
                self.dice_rolling = False
                
                # Set final dice value
                self.dice_value = self.board.roll_dice()
                
                print(f"Player {self.current_player + 1} rolled a {self.dice_value}")
                
                # Record position before move
                self.position_history.append([p.position for p in self.players])
                
                # Move player based on final dice value
                if self.players[self.current_player].move(self.dice_value, self.board):
                    # Set moved flag to track that we need to change turns after animation
                    self.moved = True
                    
                    # Record the turn in history
                    self.history.append({
                        "turn": self.turn_count,
                        "player": self.current_player,
                        "dice": self.dice_value,
                        "positions": [p.position for p in self.players]
                    })
                    self.turn_count += 1
                    
                    # Check for win
                    if self.players[self.current_player].position == 100:
                        self.game_over = True
                        self.winner = self.current_player
    
    def restart(self):
        """Restart the game with the same configuration"""
        # Re-initialize with the same config file
        self.__init__(getattr(self, 'config_file', None))
        print("Game restarted")
    
    def count_lead_changes(self) -> int:
        """Count how many times the leading player changed during the game"""
        if not self.position_history:
            return 0
        
        changes = 0
        leader = None
        
        for positions in self.position_history:
            # Find player with highest position
            current_leader = positions.index(max(positions))
            
            # Handle ties by keeping the same leader
            if positions.count(max(positions)) > 1 and leader is not None:
                if positions[leader] != max(positions):
                    leader = current_leader
                    changes += 1
            elif leader != current_leader:
                leader = current_leader
                changes += 1
        
        return changes
    
    def draw(self, screen):
        # Fill the background
        screen.fill(BORDER_COLOR)
        
        # Draw the board
        self.board.draw(screen)
        
        # Draw players
        for player in self.players:
            player.draw(screen, self.board)
        
        # Draw UI elements in the border
        # Dice value in top border
        dice_text = DICE_FONT.render(str(self.dice_value), True, WHITE)
        screen.blit(dice_text, (WIDTH // 4 - dice_text.get_width() // 2, 
                                BORDER_SIZE // 2 - dice_text.get_height() // 2))
        
        # Player turn indicator in top border
        player_text = FONT.render(f"Player {self.current_player + 1}'s Turn", True, 
                                 self.players[self.current_player].color)
        screen.blit(player_text, (WIDTH // 2 - player_text.get_width() // 2, 
                                 BORDER_SIZE // 2 - player_text.get_height() // 2))
        
        # Game over message
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            screen.blit(overlay, (0, 0))
            
            winner_text = TITLE_FONT.render(f"Player {self.winner + 1} Wins!", True, 
                                           self.players[self.winner].color)
            screen.blit(winner_text, (WIDTH // 2 - winner_text.get_width() // 2, 
                                     HEIGHT // 2 - winner_text.get_height() // 2))
            
            # Restart button
            pygame.draw.rect(screen, (150, 150, 150), (WIDTH // 2 - 60, HEIGHT // 2 + 50, 120, 40), 0, 5)
            restart_text = FONT.render("Restart", True, BLACK)
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, 
                                      HEIGHT // 2 + 60))


def export_config(variant_path, output_file):
    """Export a variant board configuration to a JSON config file"""
    try:
        # Define path to config directory
        config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)
        
        # If output_file is not an absolute path, save to config directory
        if not os.path.isabs(output_file):
            output_file = os.path.join(config_dir, output_file)
        
        # Add the variant path to Python path
        sys.path.append(variant_path)
        
        # Try to import the CustomBoard class
        from custom_board import CustomBoard
        
        # Create a board instance
        board = CustomBoard()
        
        # Get board configuration
        config = {
            "snakes": board.get_snakes(),
            "ladders": board.get_ladders(),
            "special_squares": board.get_special_squares(),
            "dice": {
                "min": 1,
                "max": 6
            },
            "players": 2
        }
        
        # Convert dictionaries to use string keys for JSON serialization
        config["snakes"] = {str(k): v for k, v in config["snakes"].items()}
        config["ladders"] = {str(k): v for k, v in config["ladders"].items()}
        config["special_squares"] = {str(k): v for k, v in config["special_squares"].items()}
        
        # Save to file
        with open(output_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"Exported configuration to {output_file}")
        return True
    except Exception as e:
        print(f"Error exporting configuration: {e}")
        return False


def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Configurable Snakes and Ladders Game")
    parser.add_argument("--config", type=str, help="Path to game configuration file (JSON)")
    parser.add_argument("--export-variant", type=str, help="Export a variant's board configuration to a JSON file")
    parser.add_argument("--output", type=str, default="variant_config.json", help="Output file for exporting variant config")
    
    args = parser.parse_args()
    
    # Export variant configuration if requested
    if args.export_variant:
        variant_path = args.export_variant
        if os.path.exists(variant_path):
            export_config(variant_path, args.output)
        else:
            # Try with generated/versions/ prefix
            full_path = os.path.join("generated/versions", args.export_variant)
            if os.path.exists(full_path):
                export_config(full_path, args.output)
            else:
                print(f"Error: Variant path not found: {args.export_variant}")
        return
    
    # Initialize game with configuration
    print(args.config)
    game = ConfigurableGame(args.config)
    
    # Main game loop
    clock = pygame.time.Clock()
    
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Handle mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # Restart button
                if game.game_over:
                    if WIDTH // 2 - 60 <= mouse_pos[0] <= WIDTH // 2 + 60 and \
                       HEIGHT // 2 + 50 <= mouse_pos[1] <= HEIGHT // 2 + 90:
                        game.restart()
        
        # Update game state
        game.update_dice()
        
        # Draw screen
        game.draw(screen)
        
        # Update display
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()