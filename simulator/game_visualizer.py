#!/usr/bin/env python3
import os
import sys
import json
import argparse
import time
import random
import pygame
from typing import Dict, List, Tuple, Any, Optional


class GameVisualizer:
    """
    Visualizes a Snakes and Ladders game replay in a style similar to configurable_game.py
    """
    
    def __init__(self, replay_file: str):
        """
        Initialize the game visualizer.
        
        Args:
            replay_file: Path to the game replay JSON file
        """
        # Initialize pygame
        pygame.init()
        
        # Load replay data
        self.replay_data = self.load_replay(replay_file)
        
        # Constants
        self.WIDTH, self.HEIGHT = 1000, 800
        self.BOARD_SIZE = 700  # Actual game board size
        self.BORDER_SIZE = 50  # Border around the board
        self.GRID_SIZE = 10
        self.SQUARE_SIZE = self.BOARD_SIZE // self.GRID_SIZE
        
        # Colors
        self.WHITE = (255, 255, 255)
        self.BLACK = (0, 0, 0)
        self.RED = (255, 0, 0)
        self.GREEN = (0, 255, 0)
        self.BLUE = (0, 0, 255)
        self.YELLOW = (255, 255, 0)
        self.PURPLE = (128, 0, 128)
        self.ORANGE = (255, 165, 0)
        self.BORDER_COLOR = (50, 50, 50)
        self.PLAYER_COLORS = [self.RED, self.BLUE, self.GREEN, self.YELLOW]
        
        # Fonts
        self.FONT = pygame.font.SysFont("Arial", 20)
        self.TITLE_FONT = pygame.font.SysFont("Arial", 36)
        self.DICE_FONT = pygame.font.SysFont("Arial", 40)
        
        # Extract key data from replay
        self.num_players = len(self.replay_data.get("final_positions", []))
        self.history = self.replay_data.get("detailed_history", [])
        self.snakes = self.replay_data.get("board_config", {}).get("snakes", {})
        self.ladders = self.replay_data.get("board_config", {}).get("ladders", {})
        
        # Convert string keys in snakes and ladders dictionaries to integers
        self.snakes = {int(k): int(v) for k, v in self.snakes.items()}
        self.ladders = {int(k): int(v) for k, v in self.ladders.items()}
        
        # Game state
        self.current_turn = 0
        self.animation_active = False
        self.animation_step = 0
        self.animation_path = []
        self.animation_player = 0
        
        # Set up the window
        self.screen = pygame.display.set_mode((self.WIDTH, self.HEIGHT))
        pygame.display.set_caption(f"Snakes and Ladders Replay Visualizer")
    
    def load_replay(self, replay_file: str) -> Dict[str, Any]:
        """
        Load game replay data from a JSON file.
        
        Args:
            replay_file: Path to the replay file
            
        Returns:
            Dictionary containing the replay data
        """
        try:
            with open(replay_file, 'r') as f:
                replay_data = json.load(f)
            
            return replay_data
        except Exception as e:
            print(f"Error loading replay file: {str(e)}")
            sys.exit(1)
    
    def get_board_positions(self) -> Dict[int, Tuple[int, int]]:
        """
        Generate board positions mapping 1-100 to (x, y) coordinates.
        
        Returns:
            Dictionary mapping positions to coordinates
        """
        positions = {}
        
        # Map 1-100 board positions to (x, y) coordinates
        for i in range(self.GRID_SIZE):
            for j in range(self.GRID_SIZE):
                # For even rows (0, 2, 4...) go left to right
                # For odd rows (1, 3, 5...) go right to left
                if i % 2 == 0:
                    position_number = (self.GRID_SIZE - i - 1) * self.GRID_SIZE + j + 1
                else:
                    position_number = (self.GRID_SIZE - i) * self.GRID_SIZE - j
                
                positions[position_number] = (
                    j * self.SQUARE_SIZE + self.BORDER_SIZE, 
                    i * self.SQUARE_SIZE + self.BORDER_SIZE
                )
        
        return positions
    
    def draw_board(self, positions: Dict[int, Tuple[int, int]]) -> None:
        """
        Draw the game board.
        
        Args:
            positions: Dictionary mapping positions to coordinates
        """
        # Draw the border
        pygame.draw.rect(self.screen, self.BORDER_COLOR, 
                         (0, 0, self.WIDTH, self.HEIGHT))
        
        # Draw the game board background
        pygame.draw.rect(self.screen, self.WHITE, 
                         (self.BORDER_SIZE, self.BORDER_SIZE, 
                          self.BOARD_SIZE, self.BOARD_SIZE))
        
        # Draw the board grid
        for i in range(self.GRID_SIZE):
            for j in range(self.GRID_SIZE):
                # Alternate colors for the squares
                if (i + j) % 2 == 0:
                    color = (200, 200, 200)
                else:
                    color = (240, 240, 240)
                
                pygame.draw.rect(self.screen, color, 
                                (j * self.SQUARE_SIZE + self.BORDER_SIZE, 
                                 i * self.SQUARE_SIZE + self.BORDER_SIZE, 
                                 self.SQUARE_SIZE, self.SQUARE_SIZE))
                
                # For even rows (0, 2, 4...) go left to right
                # For odd rows (1, 3, 5...) go right to left
                if i % 2 == 0:
                    number = (self.GRID_SIZE - i - 1) * self.GRID_SIZE + j + 1
                    # Draw right arrow for even rows (except at the end of row)
                    if j < self.GRID_SIZE - 1:
                        self.draw_arrow(j * self.SQUARE_SIZE + self.SQUARE_SIZE * 3/4 + self.BORDER_SIZE, 
                                        i * self.SQUARE_SIZE + self.SQUARE_SIZE // 2 + self.BORDER_SIZE, 
                                        "right")
                else:
                    number = (self.GRID_SIZE - i) * self.GRID_SIZE - j
                    # Draw left arrow for odd rows (except at the start of row)
                    if j > 0:
                        self.draw_arrow(j * self.SQUARE_SIZE + self.SQUARE_SIZE * 1/4 + self.BORDER_SIZE, 
                                        i * self.SQUARE_SIZE + self.SQUARE_SIZE // 2 + self.BORDER_SIZE, 
                                        "left")
                
                # Draw number in each square
                number_text = self.FONT.render(str(number), True, self.BLACK)
                self.screen.blit(number_text, (j * self.SQUARE_SIZE + self.BORDER_SIZE + 5, 
                                               i * self.SQUARE_SIZE + self.BORDER_SIZE + 5))
                
                # Draw up arrow at the end of each row (except for the top row)
                if (i % 2 == 0 and j == self.GRID_SIZE - 1) or (i % 2 == 1 and j == 0):
                    if i > 0:  # No up arrow needed for the top row
                        self.draw_arrow(j * self.SQUARE_SIZE + self.SQUARE_SIZE // 2 + self.BORDER_SIZE, 
                                        i * self.SQUARE_SIZE + self.SQUARE_SIZE * 1/4 + self.BORDER_SIZE, 
                                        "up")
        
        # Add special tile markings for start and finish
        start_pos = positions[1]
        pygame.draw.rect(self.screen, (150, 255, 150), 
                        (start_pos[0], start_pos[1], self.SQUARE_SIZE, self.SQUARE_SIZE))
        start_text = self.FONT.render("START", True, (0, 100, 0))
        self.screen.blit(start_text, (start_pos[0] + self.SQUARE_SIZE//2 - start_text.get_width()//2, 
                                     start_pos[1] + self.SQUARE_SIZE//2 - start_text.get_height()//2))
        
        # Draw checkered flag for finish
        finish_pos = positions[100]
        pygame.draw.rect(self.screen, (240, 240, 240), 
                        (finish_pos[0], finish_pos[1], self.SQUARE_SIZE, self.SQUARE_SIZE))
        
        # Create checkered pattern
        checker_size = self.SQUARE_SIZE // 4
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    pygame.draw.rect(self.screen, self.BLACK, 
                                    (finish_pos[0] + i * checker_size, 
                                     finish_pos[1] + j * checker_size, 
                                     checker_size, checker_size))
    
    def draw_arrow(self, x: float, y: float, direction: str) -> None:
        """
        Draw subtle direction arrows on the board.
        
        Args:
            x: X coordinate
            y: Y coordinate
            direction: Arrow direction ("left", "right", or "up")
        """
        arrow_size = self.SQUARE_SIZE // 10
        arrow_color = (100, 100, 100)  # Subtle gray
        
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
        pygame.draw.polygon(self.screen, arrow_color, points)
    
    def draw_snakes_and_ladders(self, positions: Dict[int, Tuple[int, int]]) -> None:
        """
        Draw snakes and ladders on the board.
        
        Args:
            positions: Dictionary mapping positions to coordinates
        """
        # Draw snakes
        for start, end in self.snakes.items():
            if start in positions and end in positions:
                start_pos = positions[start]
                end_pos = positions[end]
                
                # Draw a simple straight snake line
                pygame.draw.line(self.screen, self.PURPLE, 
                                (start_pos[0] + self.SQUARE_SIZE // 2, start_pos[1] + self.SQUARE_SIZE // 2),
                                (end_pos[0] + self.SQUARE_SIZE // 2, end_pos[1] + self.SQUARE_SIZE // 2), 5)
                
                # Draw snake head
                pygame.draw.circle(self.screen, self.PURPLE, 
                                  (start_pos[0] + self.SQUARE_SIZE // 2, start_pos[1] + self.SQUARE_SIZE // 2), 10)
                
                # Draw snake eyes
                pygame.draw.circle(self.screen, self.WHITE, 
                                  (start_pos[0] + self.SQUARE_SIZE // 2 - 3, start_pos[1] + self.SQUARE_SIZE // 2 - 3), 2)
                pygame.draw.circle(self.screen, self.WHITE, 
                                  (start_pos[0] + self.SQUARE_SIZE // 2 + 3, start_pos[1] + self.SQUARE_SIZE // 2 - 3), 2)
        
        # Draw ladders
        for start, end in self.ladders.items():
            if start in positions and end in positions:
                start_pos = positions[start]
                end_pos = positions[end]
                
                # Draw two vertical lines for ladder sides
                offset = 8
                pygame.draw.line(self.screen, self.ORANGE, 
                                (start_pos[0] + self.SQUARE_SIZE // 2 - offset, start_pos[1] + self.SQUARE_SIZE // 2),
                                (end_pos[0] + self.SQUARE_SIZE // 2 - offset, end_pos[1] + self.SQUARE_SIZE // 2), 3)
                pygame.draw.line(self.screen, self.ORANGE, 
                                (start_pos[0] + self.SQUARE_SIZE // 2 + offset, start_pos[1] + self.SQUARE_SIZE // 2),
                                (end_pos[0] + self.SQUARE_SIZE // 2 + offset, end_pos[1] + self.SQUARE_SIZE // 2), 3)
                
                # Draw ladder rungs
                dist_x = end_pos[0] - start_pos[0]
                dist_y = end_pos[1] - start_pos[1]
                distance = ((dist_x ** 2) + (dist_y ** 2)) ** 0.5
                steps = int(distance / 20)  # One rung every 20 pixels
                
                if steps > 0:
                    for i in range(0, steps + 1):
                        t = i / steps
                        rung_x = start_pos[0] + dist_x * t + self.SQUARE_SIZE // 2
                        rung_y = start_pos[1] + dist_y * t + self.SQUARE_SIZE // 2
                        
                        # Calculate perpendicular direction for rungs
                        if dist_x == 0:
                            # Vertical ladder
                            rung_pos_1 = (int(rung_x - offset), int(rung_y))
                            rung_pos_2 = (int(rung_x + offset), int(rung_y))
                        else:
                            # Angled ladder - calculate perpendicular
                            import math
                            slope = dist_y / dist_x if dist_x != 0 else float('inf')
                            perp_slope = -1 / slope if slope != 0 else 0
                            angle = math.atan(perp_slope)
                            rung_pos_1 = (int(rung_x - offset * math.cos(angle)), int(rung_y - offset * math.sin(angle)))
                            rung_pos_2 = (int(rung_x + offset * math.cos(angle)), int(rung_y + offset * math.sin(angle)))
                        
                        pygame.draw.line(self.screen, self.ORANGE, rung_pos_1, rung_pos_2, 2)
    
    def draw_players(self, positions: Dict[int, Tuple[int, int]], player_positions: List[int]) -> None:
        """
        Draw player tokens on the board.
        
        Args:
            positions: Dictionary mapping positions to coordinates
            player_positions: List of player positions
        """
        for i, position in enumerate(player_positions):
            if position > 0 and position <= 100:
                pos = positions[position]
                
                # Offset different players slightly so they don't overlap
                offset = 10 * (i % 2)
                row_offset = 10 * (i // 2)
                
                pygame.draw.circle(self.screen, self.PLAYER_COLORS[i % len(self.PLAYER_COLORS)], 
                                 (pos[0] + self.SQUARE_SIZE // 2 + offset, 
                                  pos[1] + self.SQUARE_SIZE // 2 + row_offset), 
                                 15)
    
    def draw_ui_elements(self, turn_data: Dict[str, Any]) -> None:
        """
        Draw UI elements like turn counter, dice, and event log.
        
        Args:
            turn_data: Data for the current turn
        """
        # Draw turn info in top border
        turn_text = self.FONT.render(f"Turn {turn_data['turn'] + 1}, Player {turn_data['player'] + 1}", True, self.WHITE)
        self.screen.blit(turn_text, (self.WIDTH // 4 - turn_text.get_width() // 2, 
                                     self.BORDER_SIZE // 2 - turn_text.get_height() // 2))
        
        # Draw dice in top border
        dice_text = self.DICE_FONT.render(str(turn_data['dice']), True, self.WHITE)
        self.screen.blit(dice_text, (self.WIDTH // 2 - dice_text.get_width() // 2, 
                                     self.BORDER_SIZE // 2 - dice_text.get_height() // 2))
        
        # Draw events in right side panel
        panel_x = self.BORDER_SIZE + self.BOARD_SIZE + 20
        panel_y = self.BORDER_SIZE
        
        # Draw event panel background
        pygame.draw.rect(self.screen, (240, 240, 240), 
                         (panel_x, panel_y, 
                          self.WIDTH - panel_x - 20, self.BOARD_SIZE))
        
        # Draw events header
        events_header = self.FONT.render("Events:", True, self.BLACK)
        self.screen.blit(events_header, (panel_x + 10, panel_y + 10))
        
        # Draw events list
        for i, event in enumerate(turn_data['events']):
            event_text = self.FONT.render(event, True, self.BLACK)
            self.screen.blit(event_text, (panel_x + 20, panel_y + 40 + i * 25))
        
        # Draw player positions
        positions_header = self.FONT.render("Player Positions:", True, self.BLACK)
        self.screen.blit(positions_header, (panel_x + 10, panel_y + 150))
        
        for i, pos in enumerate(turn_data['positions']):
            player_text = self.FONT.render(f"Player {i + 1}: {pos}", True, self.PLAYER_COLORS[i % len(self.PLAYER_COLORS)])
            self.screen.blit(player_text, (panel_x + 20, panel_y + 180 + i * 25))
    
    def draw_game_over(self) -> None:
        """Draw game over message if the game is complete."""
        winner = self.replay_data.get("winner")
        turns = self.replay_data.get("turns")
        
        if winner is not None:
            # Create a semi-transparent overlay
            overlay = pygame.Surface((self.WIDTH, self.HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            self.screen.blit(overlay, (0, 0))
            
            # Draw winner message
            winner_text = self.TITLE_FONT.render(f"Player {winner + 1} Wins!", True, 
                                               self.PLAYER_COLORS[winner % len(self.PLAYER_COLORS)])
            self.screen.blit(winner_text, (self.WIDTH // 2 - winner_text.get_width() // 2, 
                                          self.HEIGHT // 2 - 50))
            
            # Draw turn count
            turns_text = self.FONT.render(f"Game completed in {turns} turns", True, self.WHITE)
            self.screen.blit(turns_text, (self.WIDTH // 2 - turns_text.get_width() // 2, 
                                         self.HEIGHT // 2))
            
            # Draw lead changes
            lead_changes = self.replay_data.get("lead_changes", 0)
            lead_text = self.FONT.render(f"Lead changes: {lead_changes}", True, self.WHITE)
            self.screen.blit(lead_text, (self.WIDTH // 2 - lead_text.get_width() // 2, 
                                        self.HEIGHT // 2 + 30))
            
            # Draw restart instruction
            restart_text = self.FONT.render("Press 'R' to restart, 'ESC' to quit", True, self.WHITE)
            self.screen.blit(restart_text, (self.WIDTH // 2 - restart_text.get_width() // 2, 
                                           self.HEIGHT // 2 + 80))
    
    def handle_input(self) -> bool:
        """
        Handle user input for replay control.
        
        Returns:
            Boolean indicating whether to continue running
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                elif event.key == pygame.K_r:
                    self.current_turn = 0
                elif event.key == pygame.K_RIGHT:
                    # Advance turn
                    if self.current_turn < len(self.history) - 1:
                        self.current_turn += 1
                elif event.key == pygame.K_LEFT:
                    # Go back a turn
                    if self.current_turn > 0:
                        self.current_turn -= 1
                elif event.key == pygame.K_HOME:
                    # Go to start
                    self.current_turn = 0
                elif event.key == pygame.K_END:
                    # Go to end
                    self.current_turn = len(self.history) - 1
                elif event.key == pygame.K_SPACE:
                    # Toggle automatic replay
                    self.auto_replay = not self.auto_replay
        
        return True
    
    def run(self) -> None:
        """Run the visualization loop."""
        # Set up initial state
        self.current_turn = 0
        self.auto_replay = False
        auto_replay_delay = 1000  # milliseconds
        last_auto_advance = pygame.time.get_ticks()
        
        # Main loop
        running = True
        clock = pygame.time.Clock()
        
        while running:
            # Handle input
            running = self.handle_input()
            
            # Auto-advance if enabled
            current_time = pygame.time.get_ticks()
            if self.auto_replay and current_time - last_auto_advance > auto_replay_delay:
                if self.current_turn < len(self.history) - 1:
                    self.current_turn += 1
                else:
                    self.auto_replay = False  # Stop at the end
                
                last_auto_advance = current_time
            
            # Get current turn data
            turn_data = self.history[self.current_turn] if self.current_turn < len(self.history) else self.history[-1]
            
            # Get player positions
            player_positions = turn_data['positions']
            
            # Get board positions (mapping from position number to coordinates)
            positions = self.get_board_positions()
            
            # Draw everything
            self.draw_board(positions)
            self.draw_snakes_and_ladders(positions)
            self.draw_players(positions, player_positions)
            self.draw_ui_elements(turn_data)
            
            # Draw game over message if at the end
            if self.current_turn == len(self.history) - 1:
                self.draw_game_over()
            
            # Draw controls help
            controls_text = self.FONT.render("Controls: Left/Right arrows to navigate, Space to auto-play", True, self.WHITE)
            self.screen.blit(controls_text, (self.WIDTH // 2 - controls_text.get_width() // 2, 
                                            self.HEIGHT - 30))
            
            # Update display
            pygame.display.flip()
            
            # Cap at 60 FPS
            clock.tick(60)
        
        pygame.quit()


def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description="Visualize a Snakes and Ladders game replay")
    parser.add_argument("replay_file", type=str, help="Path to game replay JSON file")
    
    args = parser.parse_args()
    
    # Create visualizer
    visualizer = GameVisualizer(args.replay_file)
    
    # Run visualization
    visualizer.run()


if __name__ == "__main__":
    main()