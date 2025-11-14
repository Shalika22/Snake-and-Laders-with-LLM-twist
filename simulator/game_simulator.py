#!/usr/bin/env python3
import os
import sys
import json
import random
from typing import Dict, List, Tuple, Any, Optional

class GameSimulator:
    """
    A simulator for Snakes and Ladders games that can run on any board configuration.
    Tracks game statistics like turns, lead changes, and winner.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the game simulator with a configuration.
        
        Args:
            config_path: Path to a JSON configuration file. If None, uses default configuration.
        """
        self.config = self.load_config(config_path)
        self.snakes = {int(k): int(v) for k, v in self.config.get("snakes", {}).items()}
        self.ladders = {int(k): int(v) for k, v in self.config.get("ladders", {}).items()}
        
        # Get dice configuration
        dice_config = self.config.get("dice", {"min": 1, "max": 6})
        self.dice_min = int(dice_config.get("min", 1))
        self.dice_max = int(dice_config.get("max", 6))
        
        # Get player count
        self.num_players = int(self.config.get("players", 2))
    
    def load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """
        Load game configuration from file or use defaults.
        
        Args:
            config_path: Path to a JSON configuration file or None
            
        Returns:
            Dict containing the game configuration
        """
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
        
        if not config_path:
            return default_config
        
        try:
            # Check if config_path is a relative path or just a filename
            config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
            
            if not os.path.isabs(config_path):
                # First check in the config directory
                config_full_path = os.path.join(config_dir, os.path.basename(config_path))
                if not os.path.exists(config_full_path):
                    # Fallback to the specified path
                    config_full_path = config_path
            else:
                config_full_path = config_path
            
            with open(config_full_path, 'r') as f:
                config = json.load(f)
            print(f"Loaded configuration from {config_full_path}")
            return config
        except Exception as e:
            print(f"Error loading configuration file: {str(e)}")
            print("Using default configuration")
            return default_config
    
    def roll_dice(self) -> int:
        """Roll the dice based on configuration."""
        return random.randint(self.dice_min, self.dice_max)
    
    def move_player(self, position: int, steps: int) -> int:
        """
        Move a player from their current position.
        
        Args:
            position: Current position
            steps: Number of steps to move
            
        Returns:
            New position after movement, including snake/ladder effects
        """
        # Calculate new position
        new_position = position + steps
        
        # Check if the new position is beyond 100
        if new_position > 100:
            return position  # Stay in the same place if exceeding 100
        
        # Check if landed on a snake
        if new_position in self.snakes:
            new_position = self.snakes[new_position]
        
        # Check if landed on a ladder
        elif new_position in self.ladders:
            new_position = self.ladders[new_position]
        
        return new_position
    
    def simulate_game(self, dice_sequence: Optional[List[int]] = None) -> Dict[str, Any]:
        """
        Simulate a complete game.
        
        Args:
            dice_sequence: Optional pre-determined sequence of dice rolls for reproducibility
            
        Returns:
            Dictionary with game statistics
        """
        # Initialize player positions
        positions = [1] * self.num_players
        
        # Initialize statistics
        turns = 0
        winner = None
        dice_rolls = []
        detailed_history = []
        lead_changes = 0
        last_leader = None
        position_history = [[1] * self.num_players]  # Initial positions
        
        # Set up dice sequence tracker
        dice_index = 0
        
        # Run until someone wins or hit turn limit (safety)
        while winner is None and turns < 1000:
            player = turns % self.num_players
            
            # Get dice roll
            if dice_sequence and dice_index < len(dice_sequence):
                dice_value = dice_sequence[dice_index]
                dice_index += 1
            else:
                dice_value = self.roll_dice()
            
            dice_rolls.append(dice_value)
            
            # Record position before move
            old_position = positions[player]
            
            # Move player
            positions[player] = self.move_player(positions[player], dice_value)
            
            # Track events for this turn
            events = [f"Rolled {dice_value}"]
            
            if positions[player] != old_position:
                if positions[player] > old_position:
                    # Normal move or ladder
                    events.append(f"Moved from {old_position} to {positions[player]}")
                    
                    # Check if used a ladder
                    if old_position + dice_value in self.ladders and self.ladders[old_position + dice_value] == positions[player]:
                        events.append(f"Ladder! Moved from {old_position + dice_value} to {positions[player]}")
                else:
                    # Must be a snake
                    events.append(f"Moved from {old_position} to {old_position + dice_value}")
                    events.append(f"Snake! Moved from {old_position + dice_value} to {positions[player]}")
            else:
                events.append(f"Stayed at {old_position} (Cannot exceed 100)")
            
            # Check for win
            if positions[player] == 100:
                winner = player
                events.append(f"Player {player} wins!")
            
            # Record detailed turn history
            detailed_history.append({
                "turn": turns,
                "player": player,
                "dice": dice_value,
                "events": events,
                "positions": positions.copy()
            })
            
            # Record positions for lead change detection
            position_history.append(positions.copy())
            
            # Check for lead changes
            current_max_pos = max(positions)
            leaders = [i for i, pos in enumerate(positions) if pos == current_max_pos]
            current_leader = leaders[0]  # Take the first leader if tied
            
            if last_leader is not None and current_leader != last_leader:
                lead_changes += 1
                
            last_leader = current_leader
            
            # Increment turn counter
            turns += 1
        
        # Calculate moves by player
        moves_by_player = []
        for player_idx in range(self.num_players):
            player_turns = 0
            for turn_data in detailed_history:
                if turn_data["player"] == player_idx:
                    player_turns += 1
            moves_by_player.append(player_turns)
        
        # Compile results
        results = {
            "winner": winner,
            "turns": turns,
            "moves_by_player": moves_by_player,
            "final_positions": positions,
            "lead_changes": lead_changes,
            "dice_sequence": dice_rolls,
            "detailed_history": detailed_history,
            "board_config": {
                "snakes": self.snakes,
                "ladders": self.ladders,
                "special_squares": {}
            }
        }
        
        return results
    
    def save_game_log(self, results: Dict[str, Any], output_file: str) -> None:
        """
        Save game results to a JSON file.
        
        Args:
            results: Game results from simulate_game
            output_file: Path to output file
        """
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # Ensure dictionary keys are strings for JSON
        processed_results = json.loads(json.dumps(results))
        
        with open(output_file, 'w') as f:
            json.dump(processed_results, f, indent=2)
        
        print(f"Game log saved to {output_file}")


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Simulate a Snakes and Ladders game")
    parser.add_argument("--config", type=str, help="Path to game configuration file")
    parser.add_argument("--output", type=str, default="game_log.json", help="Output file for game log")
    parser.add_argument("--players", type=int, default=None, help="Override number of players")
    parser.add_argument("--verbose", action="store_true", help="Print detailed game progress")
    
    args = parser.parse_args()
    
    # Initialize simulator
    simulator = GameSimulator(args.config)
    
    # Override player count if specified
    if args.players is not None:
        simulator.num_players = args.players
    
    # Run simulation
    print(f"Running simulation with {simulator.num_players} players...")
    results = simulator.simulate_game()
    
    # Print results
    if results["winner"] is not None:
        print(f"Player {results['winner']} won in {results['turns']} turns")
    else:
        print(f"Game reached turn limit with no winner")
    
    print(f"Lead changes: {results['lead_changes']}")
    print(f"Final positions: {results['final_positions']}")
    
    # Print detailed progress if requested
    if args.verbose:
        print("\nDetailed Game History:")
        for turn in results["detailed_history"]:
            print(f"Turn {turn['turn']}: Player {turn['player']} rolled {turn['dice']}")
            for event in turn["events"]:
                print(f"  {event}")
    
    # Save results
    simulator.save_game_log(results, args.output)


if __name__ == "__main__":
    main()