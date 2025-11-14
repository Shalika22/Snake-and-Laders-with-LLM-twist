#!/usr/bin/env python3
import os
import sys
import json
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def export_variant_config(variant_name, output_file):
    """Export a variant's board configuration to a JSON config file"""
    # Define path to config directory
    config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir, exist_ok=True)
    
    # If output_file is not an absolute path, save to config directory
    if not os.path.isabs(output_file):
        output_file = os.path.join(config_dir, output_file)
    
    # Check for a specific variant
    variant_dir = os.path.join("generated/versions", variant_name)
    
    if not os.path.exists(variant_dir):
        print(f"Error: Variant '{variant_name}' not found")
        return False
    
    # Add the variant path to Python path
    sys.path.append(variant_dir)
    
    try:
        # Import the CustomBoard class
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
    except ImportError:
        print(f"Error: Could not import CustomBoard from variant '{variant_name}'")
        return False
    except Exception as e:
        print(f"Error exporting configuration: {e}")
        return False

def list_available_variants():
    """List all available variants in the generated/versions directory"""
    versions_dir = "generated/versions"
    if not os.path.exists(versions_dir):
        print("No variants found (generated/versions directory does not exist)")
        return []
    
    variants = []
    for variant_name in os.listdir(versions_dir):
        variant_dir = os.path.join(versions_dir, variant_name)
        if os.path.isdir(variant_dir) and os.path.exists(os.path.join(variant_dir, "custom_board.py")):
            variants.append(variant_name)
    
    return variants

def main():
    # Define path to config directory for output defaults
    config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
    
    parser = argparse.ArgumentParser(description="Export game variant configurations to JSON")
    parser.add_argument("--variant", type=str, help="Variant name to export")
    parser.add_argument("--output", type=str, default=os.path.join(config_dir, "variant_config.json"), 
                        help="Output file path")
    parser.add_argument("--list", action="store_true", help="List available variants")
    
    args = parser.parse_args()
    
    if args.list:
        variants = list_available_variants()
        if variants:
            print("Available variants:")
            for i, variant in enumerate(variants, 1):
                print(f"{i}. {variant}")
        else:
            print("No variants found")
        return
    
    if not args.variant:
        parser.print_help()
        return
    
    success = export_variant_config(args.variant, args.output)
    if success:
        output_file = os.path.basename(args.output)
        print(f"You can now run the game with: python game/configurable_game.py --config config/{output_file}")

if __name__ == "__main__":
    main()