#!/usr/bin/env python3
import os
import sys
import json
import re
import argparse
import datetime
import random
import ollama

def generate_game_config_phi3(output_file=None):
    """Generate a new Snakes and Ladders game configuration using Phi-3 Mini with validation"""
    
    # Create config directory relative to the current directory
    config_dir = os.path.join(os.getcwd(), "config")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir, exist_ok=True)
    
    # Generate a unique filename if not provided
    if not output_file:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = random.randint(1000, 9999)
        output_file = os.path.join(config_dir, f"phi3_config_{timestamp}_{random_suffix}.json")
    elif not os.path.isabs(output_file):
        output_file = os.path.join(config_dir, output_file)
    
    # Build a more structured prompt with examples and explicit no-comment instruction
    prompt = """Please create a valid JSON configuration for a Snakes and Ladders game following these rules:

CRITICAL RULES:
- Snakes MUST go FROM higher positions TO lower positions (e.g., 98 to 23)
- Ladders MUST go FROM lower positions TO higher positions (e.g., 13 to 76)
- All positions must be between 1 and 100
- Do NOT include any comments in the JSON
- All values must be integers (no null values)

Here's an example of a CORRECT format:
{
  "snakes": {
    "98": 23,
    "87": 54,
    "65": 33
  },
  "ladders": {
    "4": 56,
    "13": 76,
    "22": 41
  },
  "dice": {
    "min": 1,
    "max": 6
  },
  "players": 2
}

Please create a configuration with:
- 8-10 snakes, with most in the upper half (positions 50-99)
- 8-10 ladders, with most in the lower half (positions 1-50)
- Include one very long snake (dropping 30+ positions)
- Include one very long ladder (rising 30+ positions)
- Make dice range interesting (not standard 1-6)

Return ONLY valid JSON with no additional text, no comments, and no explanations.
"""
    
    print("Generating game configuration using Phi-3 Mini model...")
    
    # Make the API request
    response = ollama.generate(model='phi3:mini', prompt=prompt)
    config_text = response['response']
    
    # Remove any markdown code blocks
    if "```json" in config_text:
        config_text = config_text.split("```json")[1].split("```")[0].strip()
    elif "```" in config_text:
        config_text = config_text.split("```")[1].strip()
    
    # Clean up any remaining markdown
    config_text = config_text.strip()
    
    # Clean up JSON comments that might be causing parse errors
    # Remove single-line comments (// style)
    config_text = re.sub(r'//.*', '', config_text)
    # Remove multi-line comments (/* */ style)
    config_text = re.sub(r'/\*.*?\*/', '', config_text, flags=re.DOTALL)
    
    try:
        print(config_text)
        # Parse JSON to validate it
        config = json.loads(config_text)
        
        # Validate and correct the configuration
        corrected_config = {
            "snakes": {},
            "ladders": {},
            "dice": {"min": 1, "max": 6},
            "players": config.get("players", 2)
        }
        
        # Process snakes - ensure they go down and are within bounds
        for start_str, end in config.get("snakes", {}).items():
            start = int(start_str)
            if isinstance(end, str):
                end = int(end)
            
            # Skip invalid values
            if end is None or not (1 <= start <= 100) or not (1 <= end <= 100):
                print(f"Warning: Skipping invalid snake: {start} -> {end}")
                continue
                
            # Ensure snake goes downward
            if start > end:
                corrected_config["snakes"][str(start)] = end
            else:
                print(f"Warning: Snake direction corrected: {start} -> {end}")
                # Swap if needed
                corrected_config["snakes"][str(end)] = start
        
        # Process ladders - ensure they go up and are within bounds
        for start_str, end in config.get("ladders", {}).items():
            start = int(start_str)
            if isinstance(end, str):
                end = int(end)
            
            # Skip invalid values
            if end is None or not (1 <= start <= 100) or not (1 <= end <= 100):
                print(f"Warning: Skipping invalid ladder: {start} -> {end}")
                continue
                
            # Ensure ladder goes upward
            if start < end:
                corrected_config["ladders"][str(start)] = end
            else:
                print(f"Warning: Ladder direction corrected: {start} -> {end}")
                # Swap if needed
                corrected_config["ladders"][str(end)] = start
        
        # Process dice
        if "dice" in config and isinstance(config["dice"], dict):
            min_val = config["dice"].get("min")
            max_val = config["dice"].get("max")
            
            if min_val is not None and max_val is not None and min_val <= max_val:
                corrected_config["dice"]["min"] = int(min_val)
                corrected_config["dice"]["max"] = int(max_val)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # Add metadata to the configuration
        corrected_config["_metadata"] = {
            "generated_at": datetime.datetime.now().isoformat(),
            "source": "ollama-phi3:mini",
            "corrected": True if corrected_config != config else False
        }
        
        # Save to file
        with open(output_file, 'w') as f:
            json.dump(corrected_config, f, indent=2)
        
        print(f"Configuration saved to {output_file}")
        return output_file
        
    except json.JSONDecodeError as e:
        print(f"Error: Generated content is not valid JSON: {e}")
        print("Raw content:")
        print(config_text)
        
        # Try to salvage by creating a basic valid configuration
        print("Creating fallback configuration...")
        fallback_config = {
            "snakes": {
                "98": 54,
                "87": 36,
                "76": 53,
                "65": 33,
                "93": 40,
                "82": 20,
                "71": 29,
                "60": 42
            },
            "ladders": {
                "4": 56,
                "9": 31,
                "14": 48,
                "23": 68,
                "28": 84,
                "36": 44,
                "51": 67,
                "55": 76
            },
            "dice": {
                "min": 2,
                "max": 8
            },
            "players": 2,
            "_metadata": {
                "generated_at": datetime.datetime.now().isoformat(),
                "source": "fallback-after-phi3-failure",
                "error": str(e)
            }
        }
        
        with open(output_file, 'w') as f:
            json.dump(fallback_config, f, indent=2)
        
        print(f"Fallback configuration saved to {output_file}")
        return output_file
    except Exception as e:
        print(f"Error: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate a Snakes and Ladders configuration using Phi-3 Mini")
    parser.add_argument("--output", type=str, help="Output file path")
    parser.add_argument("--compare", action="store_true", help="Launch visualizer after generation to compare with default")
    
    args = parser.parse_args()
    
    config_file = generate_game_config_phi3(args.output)
    
    if config_file:
        print("\nGame configuration generated successfully!")
        print("\nTo visualize this configuration:")
        print(f"  python visualization/config_visualizer.py")
        print("\nTo play the game with this configuration:")
        print(f"  python game/configurable_game.py --config {os.path.basename(config_file)}")
        
        # Automatically launch the visualizer if requested
        if args.compare:
            print("\nLaunching visualizer for comparison...")
            import subprocess
            subprocess.Popen([sys.executable, "visualization/config_visualizer.py"])

if __name__ == "__main__":
    main()