#!/usr/bin/env python3
import os
import sys
import json
import argparse
import datetime
import random
# from api.anthropic_api import AnthropicAPI
import ollama


def generate_game_config(output_file=None):
    """Generate a new Snakes and Ladders game configuration using Anthropic's API"""
    
    # Create config directory relative to the current directory
    config_dir = os.path.join(os.getcwd(), "config")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir, exist_ok=True)
    
    # Generate a unique filename if not provided
    if not output_file:
        # Create a timestamp and random number for uniqueness
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        random_suffix = random.randint(1000, 9999)
        output_file = os.path.join(config_dir, f"llama_config_{timestamp}_{random_suffix}.json")
    elif not os.path.isabs(output_file):
        output_file = os.path.join(config_dir, output_file)
    
    # Initialize API client
    # api = AnthropicAPI()
    
    # Build the prompt
    prompt = """Please create a JSON configuration for a Snakes and Ladders game (also known as Chutes and Ladders) that is DISTINCTLY DIFFERENT from a standard game.

The configuration should be in the following format:
```json
{
  "snakes": {
    "position": destination, #("50" : 23)
    ...
  },
  "ladders": {
    "position": destination, #("13" : 26)
    ...
  },
  "dice": {
    "min": 10,
    "max": 20
  },
  "players": 2
}
```

Where:
- "snakes" is a dictionary mapping starting position to ending position (ending position is always a lower number than starting position)
- "ladders" is a dictionary mapping starting position to ending position (ending position is always a higher number than starting position)
- The game board has positions from 1 to 100
- Position 100 is the winning position
- The paths of any snakes or ladders should not overlap or form loops

Please make this configuration UNIQUE and INTERESTING with:
- include a single long snake. 
- include a single long ladder.
- Place more snakes in the upper half of the board (positions 50-99)
- Place more ladders in the lower half of the board (positions 1-50)
- Create some interesting strategic decisions (e.g., risky positions with both snakes and ladders nearby)
- No infinite loops possible
- The configuration should be in valid JSON format

IMPORTANT RULES:
- Snakes ALWAYS go from a higher position to a lower position (e.g., 98 to 23)
- Ladders ALWAYS go from a lower position to a higher position (e.g., 13 to 76)

Return ONLY the JSON configuration without any additional text or explanation.
"""
    
    print("Generating game configuration using Llama model...")
    
    # Make the API request
    response = ollama.generate(model='llama3.2',
    prompt=prompt)
    
    
    # Extract the generated configuration
    # config_text = response['content'][0]['text'].strip()
    config_text = response['response']
    
    # Remove any markdown code blocks that might be present
    if "```json" in config_text:
        config_text = config_text.split("```json")[1].split("```")[0].strip()
    elif "```" in config_text:
        config_text = config_text.split("```")[1].strip()
    
    # Clean up any remaining markdown
    config_text = config_text.strip()
    
    try:
        print(config_text)
        # Parse JSON to validate it
        config = json.loads(config_text)
        
        # Validate the configuration
        if not isinstance(config.get("snakes"), dict) or not isinstance(config.get("ladders"), dict):
            raise ValueError("Configuration must include 'snakes' and 'ladders' dictionaries")
        
        # Create directory if it doesn't exist (including parent directories)
        os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
        
        # Add metadata to the configuration
        config["_metadata"] = {
            "generated_at": datetime.datetime.now().isoformat(),
            "source": "ollama-llama3.2:1b"
        }
        
        # Save to file
        with open(output_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"Configuration saved to {output_file}")
        
        # Return the path to the saved file
        return output_file
        
    except json.JSONDecodeError as e:
        print(f"Error: Generated content is not valid JSON: {e}")
        print("Raw content:")
        print(config_text)
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Generate a Snakes and Ladders game configuration using Anthropic API")
    parser.add_argument("--output", type=str, help="Output file path")
    parser.add_argument("--compare", action="store_true", help="Launch visualizer after generation to compare with default")
    
    args = parser.parse_args()
    
    config_file = generate_game_config(args.output)
    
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