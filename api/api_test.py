#!/usr/bin/env python3
"""
Simple test script to try the Anthropic API directly for game configuration generation.
This is helpful for testing and refining the prompt before incorporating it into the main script.
"""

import os
import json
from dotenv import load_dotenv
from api.anthropic_api import AnthropicAPI

# Load environment variables
load_dotenv()

def test_game_config_generation():
    """Test generating a game configuration directly"""
    
    # Initialize API
    api = AnthropicAPI()
    
    # Create the prompt
    prompt = """Please create a JSON configuration for a Snakes and Ladders game.

The configuration should be in the following format:
```json
{
  "snakes": {
    "[position]": [destination],
    ...
  },
  "ladders": {
    "[position]": [destination],
    ...
  },
  "dice": {
    "min": 1,
    "max": 6
  },
  "players": 2
}
```

Where:
- "snakes" is a dictionary mapping starting positions to ending positions (always a lower number)
- "ladders" is a dictionary mapping starting positions to ending positions (always a higher number)
- The game board has positions from 1 to 100
- Position 100 is the winning position
- The paths of any snakes or ladders should not overlap or form loops

Please provide a valid, well-balanced configuration with:
- Between 8-12 snakes
- Between 8-12 ladders
- Spread across the board for interesting gameplay
- No infinite loops possible
- The configuration should be in valid JSON format

Return ONLY the JSON configuration without any additional text or explanation.
"""
    
    # Make the API request
    print("Requesting game configuration...")
    
    response = api.send_message(
        messages=[
            {"role": "user", "content": prompt}
        ],
        system="You are a game design assistant that specializes in board game configurations. Return ONLY valid JSON without any additional text or markdown formatting.",
        max_tokens=1024,
        temperature=0.7
    )
    
    # Extract the response
    response_text = response['content'][0]['text'].strip()
    
    # Clean up possible markdown formatting
    if "```json" in response_text:
        json_content = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        json_content = response_text.split("```")[1].strip()
    else:
        json_content = response_text
    
    # Print the raw response for inspection
    print("\nRaw API Response:\n")
    print(response_text)
    
    try:
        # Try to parse as JSON
        config = json.loads(json_content)
        
        # Print formatted JSON
        print("\nParsed JSON Configuration:\n")
        print(json.dumps(config, indent=2))
        
        # Validate basic structure
        if "snakes" not in config or "ladders" not in config:
            print("\n⚠️ Warning: Configuration is missing required 'snakes' or 'ladders' fields")
        else:
            print(f"\n✅ Valid configuration with {len(config['snakes'])} snakes and {len(config['ladders'])} ladders")
            
        # Offer to save the configuration
        save = input("\nSave this configuration? (y/n): ")
        if save.lower() == 'y':
            # Create config directory in current directory
            config_dir = os.path.join(os.getcwd(), "config")
            os.makedirs(config_dir, exist_ok=True)
            
            filename = os.path.join(config_dir, "claude_generated_config.json")
            with open(filename, 'w') as f:
                json.dump(config, f, indent=2)
            print(f"Configuration saved to {filename}")
            
            # Print command to visualize it
            print("\nTo visualize this configuration:")
            print("  python visualization/config_visualizer.py")
            
            # Print command to run the game with it
            print("\nTo play the game with this configuration:")
            print("  python game/configurable_game.py --config claude_generated_config.json")
            
    except json.JSONDecodeError as e:
        print(f"\n❌ Error: Could not parse as JSON: {e}")
    
if __name__ == "__main__":
    test_game_config_generation()