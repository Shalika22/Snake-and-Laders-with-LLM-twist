#!/usr/bin/env python3
import os
import sys
import json
import time
import random
import statistics
from typing import Dict, List, Tuple, Any, Optional
from concurrent.futures import ProcessPoolExecutor, as_completed
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the GameSimulator
from simulator.game_simulator import GameSimulator


class BatchSimulator:
    """
    Runs multiple simulations on different board configurations and provides analysis.
    """
    
    def __init__(self, base_config_path: Optional[str] = None, variant_config_path: Optional[str] = None):
        """
        Initialize the batch simulator.
        
        Args:
            base_config_path: Path to the base configuration file
            variant_config_path: Path to the variant configuration file
        """
        self.base_config_path = base_config_path
        self.variant_config_path = variant_config_path
        
        # Initialize simulators
        self.base_simulator = GameSimulator(base_config_path)
        self.variant_simulator = GameSimulator(variant_config_path) if variant_config_path else None
    
    def _run_simulation(self, simulator: GameSimulator, simulation_id: int) -> Dict[str, Any]:
        """
        Run a single simulation with a given ID.
        
        Args:
            simulator: The GameSimulator instance
            simulation_id: ID for this simulation (for tracking)
            
        Returns:
            Result dictionary with simulation data and metadata
        """
        seed = random.randint(0, 2**32 - 1)
        random.seed(seed)
        
        results = simulator.simulate_game()
        results["simulation_id"] = simulation_id
        results["random_seed"] = seed
        
        return results
    
    def run_batch(self, num_simulations: int, parallel: bool = True) -> Dict[str, Any]:
        """
        Run a batch of simulations on base and variant configurations.
        
        Args:
            num_simulations: Number of simulations to run
            parallel: Whether to use parallel execution
            
        Returns:
            Dictionary with aggregate results and comparisons
        """
        print(f"Running {num_simulations} simulations...")
        start_time = time.time()
        
        # Results storage
        base_results = []
        variant_results = []
        
        if parallel:
            # Run simulations in parallel
            with ProcessPoolExecutor() as executor:
                # Submit base simulations
                base_futures = [
                    executor.submit(self._run_simulation, self.base_simulator, i)
                    for i in range(num_simulations)
                ]
                
                # If variant exists, submit variant simulations
                variant_futures = []
                if self.variant_simulator:
                    variant_futures = [
                        executor.submit(self._run_simulation, self.variant_simulator, i)
                        for i in range(num_simulations)
                    ]
                
                # Collect base results
                for i, future in enumerate(as_completed(base_futures)):
                    try:
                        result = future.result()
                        base_results.append(result)
                        if (i + 1) % 10 == 0 or i + 1 == num_simulations:
                            print(f"Completed {i + 1}/{num_simulations} base simulations")
                    except Exception as e:
                        print(f"Error in base simulation: {str(e)}")
                
                # Collect variant results
                for i, future in enumerate(as_completed(variant_futures)):
                    try:
                        result = future.result()
                        variant_results.append(result)
                        if (i + 1) % 10 == 0 or i + 1 == num_simulations:
                            print(f"Completed {i + 1}/{num_simulations} variant simulations")
                    except Exception as e:
                        print(f"Error in variant simulation: {str(e)}")
        else:
            # Run sequentially for easier debugging
            for i in range(num_simulations):
                # Base simulation
                base_result = self._run_simulation(self.base_simulator, i)
                base_results.append(base_result)
                
                # Variant simulation
                if self.variant_simulator:
                    variant_result = self._run_simulation(self.variant_simulator, i)
                    variant_results.append(variant_result)
                
                if (i + 1) % 10 == 0 or i + 1 == num_simulations:
                    print(f"Completed {i + 1}/{num_simulations} simulations")
        
        elapsed_time = time.time() - start_time
        print(f"Batch completed in {elapsed_time:.2f} seconds")
        
        # Analyze results
        analysis = self._analyze_results(base_results, variant_results)
        
        return {
            "base_summary": analysis["base_summary"],
            "variant_summary": analysis["variant_summary"] if variant_results else None,
            "comparison": analysis["comparison"] if variant_results else None,
            "sample_games": {
                "base": self._get_sample_games(base_results, 3),
                "variant": self._get_sample_games(variant_results, 3) if variant_results else None
            }
        }
    
    def _analyze_results(self, base_results: List[Dict[str, Any]], 
                         variant_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze simulation results and compute statistics.
        
        Args:
            base_results: List of base configuration results
            variant_results: List of variant configuration results
            
        Returns:
            Dictionary with analysis data
        """
        # Analyze base results
        base_summary = self._compute_summary(base_results)
        
        # Analyze variant results if available
        variant_summary = None
        if variant_results:
            variant_summary = self._compute_summary(variant_results)
        
        # Compare base and variant if both available
        comparison = None
        if base_summary and variant_summary:
            comparison = {
                "game_length": {
                    "base_mean": base_summary["avg_turns"],
                    "variant_mean": variant_summary["avg_turns"],
                    "change": variant_summary["avg_turns"] - base_summary["avg_turns"]
                },
                "win_distribution": {
                    "base": self._compute_win_distribution(base_results),
                    "variant": self._compute_win_distribution(variant_results),
                    "base_balance": self._compute_balance_score(base_results),
                    "variant_balance": self._compute_balance_score(variant_results),
                    "balance_change": self._compute_balance_score(variant_results) - self._compute_balance_score(base_results)
                },
                "lead_changes": {
                    "base_mean": base_summary["avg_lead_changes"],
                    "variant_mean": variant_summary["avg_lead_changes"],
                    "change": variant_summary["avg_lead_changes"] - base_summary["avg_lead_changes"]
                },
                "interestingness": {
                    "base_score": self._compute_interestingness(base_results),
                    "variant_score": self._compute_interestingness(variant_results),
                    "change": self._compute_interestingness(variant_results) - self._compute_interestingness(base_results)
                }
            }
        
        return {
            "base_summary": base_summary,
            "variant_summary": variant_summary,
            "comparison": comparison
        }
    
    def _compute_summary(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compute summary statistics for a set of simulation results.
        
        Args:
            results: List of simulation results
            
        Returns:
            Dictionary with summary statistics
        """
        if not results:
            return None
        
        # Extract key metrics
        turns = [r["turns"] for r in results]
        lead_changes = [r["lead_changes"] for r in results]
        winners = [r["winner"] for r in results if r["winner"] is not None]
        
        # Count wins by player
        player_wins = {}
        for winner in winners:
            player_wins[winner] = player_wins.get(winner, 0) + 1
        
        summary = {
            "total_games": len(results),
            "avg_turns": sum(turns) / len(turns) if turns else 0,
            "min_turns": min(turns) if turns else 0,
            "max_turns": max(turns) if turns else 0,
            "std_dev_turns": statistics.stdev(turns) if len(turns) > 1 else 0,
            "median_turns": statistics.median(turns) if turns else 0,
            "avg_lead_changes": sum(lead_changes) / len(lead_changes) if lead_changes else 0,
            "max_lead_changes": max(lead_changes) if lead_changes else 0,
            "player_wins": player_wins
        }
        
        # Add player-specific win counts for convenience
        num_players = self.base_simulator.num_players
        for i in range(num_players):
            summary[f"player{i}_wins"] = player_wins.get(i, 0)
        
        return summary
    
    def _compute_win_distribution(self, results: List[Dict[str, Any]]) -> Dict[int, float]:
        """
        Compute the distribution of wins across players.
        
        Args:
            results: List of simulation results
            
        Returns:
            Dictionary mapping player IDs to win percentage
        """
        winners = [r["winner"] for r in results if r["winner"] is not None]
        total_games = len(winners)
        
        if total_games == 0:
            return {}
        
        distribution = {}
        for i in range(self.base_simulator.num_players):
            wins = winners.count(i)
            distribution[str(i)] = wins / total_games
        
        return distribution
    
    def _compute_balance_score(self, results: List[Dict[str, Any]]) -> float:
        """
        Compute a balance score (0-1) based on how evenly distributed wins are.
        1.0 means perfectly balanced, 0.0 means one player wins everything.
        
        Args:
            results: List of simulation results
            
        Returns:
            Balance score between 0 and 1
        """
        distribution = self._compute_win_distribution(results)
        
        if not distribution:
            return 0.0
        
        # If only one player is winning, score is 0
        if len(distribution) == 1:
            return 0.0
        
        # Calculate how far the distribution is from perfectly even
        num_players = self.base_simulator.num_players
        ideal = 1.0 / num_players
        
        # Calculate sum of differences from ideal
        score = 1.0 - sum(abs(value - ideal) for value in distribution.values()) / 2
        
        return score
    
    def _compute_interestingness(self, results: List[Dict[str, Any]]) -> float:
        """
        Compute an "interestingness" score based on various game aspects.
        
        Args:
            results: List of simulation results
            
        Returns:
            Interestingness score (0-1)
        """
        if not results:
            return 0.0
        
        # Normalize game length (ideal is 20-50 turns)
        turns = [r["turns"] for r in results]
        avg_turns = sum(turns) / len(turns)
        
        # Normalize toward an ideal range of turns (20-50)
        if avg_turns < 20:
            length_score = avg_turns / 20
        elif avg_turns > 100:
            length_score = 1.0 - min(1.0, (avg_turns - 100) / 100)
        elif avg_turns > 50:
            length_score = 1.0 - min(1.0, (avg_turns - 50) / 50)
        else:
            length_score = 1.0
        
        # Lead change score - more lead changes = more interesting
        lead_changes = [r["lead_changes"] for r in results]
        avg_lead_changes = sum(lead_changes) / len(lead_changes)
        
        # Normalize lead changes
        lead_change_score = min(1.0, avg_lead_changes / 10)
        
        # Balance score
        balance_score = self._compute_balance_score(results)
        
        # Combine metrics with weights
        interestingness = (
            0.4 * length_score +
            0.4 * lead_change_score +
            0.2 * balance_score
        )
        
        return interestingness
    
    def _get_sample_games(self, results: List[Dict[str, Any]], count: int) -> List[Dict[str, Any]]:
        """
        Get a sample of games for detailed review.
        
        Args:
            results: List of simulation results
            count: Number of sample games to return
            
        Returns:
            List of sample game results
        """
        if not results or count <= 0:
            return []
        
        # Try to get diverse examples
        samples = []
        
        # Sort by number of turns
        sorted_by_turns = sorted(results, key=lambda r: r["turns"])
        
        if len(sorted_by_turns) >= 3:
            # Get shortest game
            samples.append(sorted_by_turns[0])
            
            # Get a game of medium length
            middle_idx = len(sorted_by_turns) // 2
            samples.append(sorted_by_turns[middle_idx])
            
            # Get a game with many lead changes
            sorted_by_lead_changes = sorted(results, key=lambda r: r["lead_changes"], reverse=True)
            for game in sorted_by_lead_changes:
                if game not in samples:
                    samples.append(game)
                    break
        else:
            # If we don't have many games, just use what we have
            samples = sorted_by_turns[:count]
        
        # Limit to requested count
        return samples[:count]
    
    def save_results(self, results: Dict[str, Any], output_file: str) -> None:
        """
        Save analysis results to a JSON file.
        
        Args:
            results: Analysis results
            output_file: Path to output file
        """
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # Ensure dictionary keys are strings for JSON
        processed_results = json.loads(json.dumps(results))
        
        with open(output_file, 'w') as f:
            json.dump(processed_results, f, indent=2)
        
        print(f"Analysis results saved to {output_file}")


def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description="Run batch simulations of Snakes and Ladders games")
    parser.add_argument("--base", type=str, help="Path to base configuration file")
    parser.add_argument("--variant", type=str, help="Path to variant configuration file")
    parser.add_argument("--simulations", type=int, default=100, help="Number of simulations to run")
    parser.add_argument("--output", type=str, default="comparison_results.json", help="Output file for analysis results")
    parser.add_argument("--no-parallel", action="store_true", help="Disable parallel execution")
    
    args = parser.parse_args()
    
    # Initialize batch simulator
    print(f"Initializing batch simulator with configurations:")
    print(f"  Base: {args.base or 'Default'}")
    print(f"  Variant: {args.variant or 'None'}")
    
    batch_simulator = BatchSimulator(args.base, args.variant)
    
    # Run batch simulations
    print(f"Running {args.simulations} simulations...")
    results = batch_simulator.run_batch(args.simulations, not args.no_parallel)
    
    # Print summary
    print("\nSimulation Summary:")
    print("-" * 50)
    
    print("Base Configuration:")
    base_summary = results["base_summary"]
    print(f"  Average turns: {base_summary['avg_turns']:.2f}")
    print(f"  Turn range: {base_summary['min_turns']} - {base_summary['max_turns']}")
    print(f"  Average lead changes: {base_summary['avg_lead_changes']:.2f}")
    
    if results["variant_summary"]:
        print("\nVariant Configuration:")
        variant_summary = results["variant_summary"]
        print(f"  Average turns: {variant_summary['avg_turns']:.2f}")
        print(f"  Turn range: {variant_summary['min_turns']} - {variant_summary['max_turns']}")
        print(f"  Average lead changes: {variant_summary['avg_lead_changes']:.2f}")
    
    if results["comparison"]:
        print("\nComparison:")
        comparison = results["comparison"]
        print(f"  Game Length: {comparison['game_length']['base_mean']:.1f} → {comparison['game_length']['variant_mean']:.1f} ({comparison['game_length']['change']:+.1f})")
        print(f"  Lead Changes: {comparison['lead_changes']['base_mean']:.1f} → {comparison['lead_changes']['variant_mean']:.1f} ({comparison['lead_changes']['change']:+.1f})")
        print(f"  Balance Score: {comparison['win_distribution']['base_balance']:.3f} → {comparison['win_distribution']['variant_balance']:.3f} ({comparison['win_distribution']['balance_change']:+.3f})")
        print(f"  Interestingness: {comparison['interestingness']['base_score']:.3f} → {comparison['interestingness']['variant_score']:.3f} ({comparison['interestingness']['change']:+.3f})")
    
    # Save results
    batch_simulator.save_results(results, args.output)


if __name__ == "__main__":
    main()