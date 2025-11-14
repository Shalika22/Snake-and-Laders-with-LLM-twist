# Snakes and Ladders Simulation and Visualization

This repository contains a comprehensive suite of tools for simulating, visualizing, and analyzing the classic board game "Snakes and Ladders" with configurable board layouts and game mechanics.

## 📋 Overview

The project provides tools for:
- Creating custom board configurations with different snake and ladder positions
- Simulating games with configurable parameters (number of players, dice rules, etc.)
- Visualizing game boards and gameplay in real-time
- Analyzing game statistics and comparing different board configurations
- Generating new board configurations using Claude AI

## 🗂️ Directory Structure

```
.
├── .env                            # Environment variables (API keys)
├── README.md                       # This file
├── api/                            # API integration
│   ├── anthropic_api.py            # Wrapper for Anthropic's Claude API
│   └── api_test.py                 # Test script for API functions
├── config/                         # Game configurations
│   ├── my_variant.json             # Custom board configuration
│   ├── variant_replay.json         # Game replay data
│   ├── modified_variant_replay.json # Modified game replay data
│   ├── claude_generated_config.json # AI-generated configuration
│   └── claude_config_*.json        # Additional AI-generated configurations
├── control_panel.py                # GUI control panel for game variants
├── config_generator.py             # Script to generate board configurations using Claude
├── llama_config_generator.py       # Script to generate board configurations using Llama
├── export_config.py                # Utility to export variant configs to JSON
├── game/                           # Game implementation
│   └── configurable_game.py        # Main game with configurable board
├── simulator/                      # Game simulation tools
│   ├── game_simulator.py           # Engine for simulating games
│   ├── batch_simulator.py          # Run multiple simulations in batch
│   ├── game_visualizer.py          # Visualize game replays
│   └── results/                    # Simulation results
│       ├── comparison.json         # Comparison between configurations
│       └── game_log.json           # Individual game logs
└── visualization/                  # Visualization tools
    ├── __init__.py                 # Package initialization
    └── config_visualizer.py        # Tool to visualize board configurations
```

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Required packages: pygame, tkinter, requests, ollama

### Installation

1. Clone this repository:
   ```
   git clone https://github.com/yourusername/snakes-and-ladders.git
   cd snakes-and-ladders
   ```

2. Install required dependencies:
   ```
   pip install pygame requests python-dotenv ollama
   ```

3. Install Ollama
   - Follow instructions based on the main page https://github.com/ollama/ollama
   - Launch Ollama application

4. Download Llama model
   - In the terminal, run the following command
   ```
   ollama pull llama3.2
   ```
   This will download the llama3.2 model with 3B parameters and make it available to run locally

### Running the Game

To play the game with the default configuration:
```
python game/configurable_game.py
```

To play with a custom configuration:
```
python game/configurable_game.py --config config/my_variant.json
```

## 🎮 Game Features

### Game Modes
- **Single Game**: Play a standard game with visual interface
- **Simulation**: Run headless simulations for analysis
- **Replay**: Visualize a previously played or simulated game

### Custom Board Creation
Create your own board configuration with custom:
- Snake positions and destinations
- Ladder positions and destinations
- Special square effects
- Dice rules

## 🔧 Tools and Utilities

### Control Panel
```
python control_panel.py
```
Provides a GUI to select and visualize different game variants.

### Board Visualizer
```
python visualization/config_visualizer.py
```
Visualize and compare different board configurations side by side.

### Game Simulator
```
python simulator/game_simulator.py --config config/my_variant.json
```
Simulate games with specified configurations and save replay data.

### Batch Simulator
```
python simulator/batch_simulator.py --base config/my_variant.json --variant config/claude_generated_config.json --simulations 1000
```
Run many simulations to compare different board configurations statistically.

### AI Configuration Generator
```
python llama_config_generator.py --output my_new_config.json
```
Generate a new board configuration using Llama models via Ollama.

## 📊 Analysis Features

The simulator tracks various statistics:
- Game length (turns)
- Win rates for different players
- Game "interestingness" metrics (lead changes, etc.)
- Effectiveness of different board elements

## 🤖 AI Integration

This project integrates with Anthropic's Claude API to:
- Generate novel board configurations
- Analyze game balance and fairness
- Create descriptions and visualizations

## 📝 License

[MIT License](LICENSE)

## 🙏 Acknowledgements

- The classic game of Snakes and Ladders for inspiration
- Anthropic for providing the Claude API
- pygame and other open source libraries