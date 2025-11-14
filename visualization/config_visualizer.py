#!/usr/bin/env python3
import os
import sys
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import traceback

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class ConfigBoardVisualizer:
    """
    A GUI tool to visualize and compare Snakes and Ladders boards based on JSON config files.
    This tool loads board configurations from JSON files instead of Python classes.
    """
    
    def __init__(self, root):
        self.root = root
        self.root.title("Snakes and Ladders Config Visualizer")
        self.root.geometry("1400x800")
        
        # Dictionary of loaded configurations
        self.board_configs = {}
        
        # Define path to config directory
        self.config_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config")
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir, exist_ok=True)
        
        # Load default configuration
        self.load_default_config()
        
        # Set up the main frame
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Controls frame (top)
        self.controls_frame = ttk.Frame(self.main_frame, padding="5")
        self.controls_frame.pack(fill=tk.X, pady=10)
        
        # Left board selection and load button
        ttk.Label(self.controls_frame, text="Left Board:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.left_board_var = tk.StringVar(value=list(self.board_configs.keys())[0] if self.board_configs else "")
        self.left_board_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.left_board_var, values=list(self.board_configs.keys()), width=30)
        self.left_board_dropdown.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        self.left_board_dropdown.bind("<<ComboboxSelected>>", self.redraw_boards)
        
        self.left_load_button = ttk.Button(self.controls_frame, text="Load Config", command=lambda: self.load_config_file("left"))
        self.left_load_button.grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        
        # Right board selection and load button
        ttk.Label(self.controls_frame, text="Right Board:").grid(row=0, column=3, padx=5, pady=5, sticky=tk.W)
        self.right_board_var = tk.StringVar(value=list(self.board_configs.keys())[0] if self.board_configs else "")
        self.right_board_dropdown = ttk.Combobox(self.controls_frame, textvariable=self.right_board_var, values=list(self.board_configs.keys()), width=30)
        self.right_board_dropdown.grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.right_board_dropdown.bind("<<ComboboxSelected>>", self.redraw_boards)
        
        self.right_load_button = ttk.Button(self.controls_frame, text="Load Config", command=lambda: self.load_config_file("right"))
        self.right_load_button.grid(row=0, column=5, padx=5, pady=5, sticky=tk.W)
        
        # Display options
        ttk.Label(self.controls_frame, text="Display Options:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        
        # Highlight differences checkbox
        self.highlight_diffs_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.controls_frame, text="Highlight Differences", variable=self.highlight_diffs_var, command=self.redraw_boards).grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Show snakes checkbox
        self.show_snakes_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.controls_frame, text="Show Snakes", variable=self.show_snakes_var, command=self.redraw_boards).grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        
        # Show ladders checkbox
        self.show_ladders_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.controls_frame, text="Show Ladders", variable=self.show_ladders_var, command=self.redraw_boards).grid(row=1, column=3, padx=5, pady=5, sticky=tk.W)
        
        # Show board positions checkbox
        self.show_positions_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.controls_frame, text="Show Positions", variable=self.show_positions_var, command=self.redraw_boards).grid(row=1, column=4, padx=5, pady=5, sticky=tk.W)
        
        # Action buttons
        self.scan_button = ttk.Button(self.controls_frame, text="Scan for Configs", command=self.scan_for_configs)
        self.scan_button.grid(row=1, column=5, padx=5, pady=5, sticky=tk.W)
        
        self.export_button = ttk.Button(self.controls_frame, text="Export Config", command=self.export_config)
        self.export_button.grid(row=1, column=6, padx=5, pady=5, sticky=tk.W)
        
        # Edit button - to edit the current config
        self.edit_button = ttk.Button(self.controls_frame, text="Edit Config", command=self.edit_config)
        self.edit_button.grid(row=1, column=7, padx=5, pady=5, sticky=tk.W)
        
        # Boards frame (bottom)
        self.boards_frame = ttk.Frame(self.main_frame)
        self.boards_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left and right board frames
        self.left_frame = ttk.LabelFrame(self.boards_frame, text="Left Board")
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.right_frame = ttk.LabelFrame(self.boards_frame, text="Right Board")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Canvas for drawing boards
        self.left_canvas = tk.Canvas(self.left_frame, bg="white")
        self.left_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.right_canvas = tk.Canvas(self.right_frame, bg="white")
        self.right_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Differences frame (middle)
        self.diff_frame = ttk.LabelFrame(self.boards_frame, text="Differences")
        self.diff_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.diff_text = tk.Text(self.diff_frame, width=30, wrap=tk.WORD)
        self.diff_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Board dimensions
        self.grid_size = 10
        self.square_size = 50
        self.board_size = self.grid_size * self.square_size
        
        # Wait until window is fully loaded before drawing
        self.root.update_idletasks()
        self.left_canvas.update_idletasks()
        self.right_canvas.update_idletasks()
        
        # Set up canvas resize handling
        self.left_canvas.bind("<Configure>", lambda e: self.redraw_boards())
        self.right_canvas.bind("<Configure>", lambda e: self.redraw_boards())
        
        # Scan for configs on startup
        self.scan_for_configs()
        
        # Draw initial boards with delay to ensure canvas is ready
        self.root.after(100, self.redraw_boards)
    
    def load_default_config(self):
        """Load the default board configuration"""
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
            }
        }
        
        self.board_configs["Default"] = default_config
    
    def scan_for_configs(self):
        """Scan for JSON config files in the config directory"""
        # Clear existing configs except Default
        default_config = self.board_configs.get("Default")
        self.board_configs = {"Default": default_config} if default_config else {}
        
        # Look for JSON files
        json_files = []
        
        # 1. Look in config directory
        if os.path.exists(self.config_dir):
            for file in os.listdir(self.config_dir):
                if file.endswith(".json"):
                    json_files.append(os.path.join(self.config_dir, file))
        
        # 2. Look in current directory as fallback
        for file in os.listdir("."):
            if file.endswith(".json"):
                json_files.append(file)
        
        # Load each JSON file
        for file_path in json_files:
            try:
                with open(file_path, 'r') as f:
                    config = json.load(f)
                
                # Check if it looks like a board config
                if "snakes" in config or "ladders" in config:
                    name = os.path.basename(file_path)
                    self.board_configs[name] = config
                    print(f"Loaded config from {file_path}")
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
        
        # Update dropdown values
        self.update_dropdown_values()
        
        messagebox.showinfo("Scan Complete", f"Found {len(self.board_configs)} board configurations")
    
    def update_dropdown_values(self):
        """Update the dropdown menus with available configurations"""
        config_names = list(self.board_configs.keys())
        
        self.left_board_dropdown['values'] = config_names
        self.right_board_dropdown['values'] = config_names
        
        # Set default selections if needed
        if self.left_board_var.get() not in self.board_configs and config_names:
            self.left_board_var.set(config_names[0])
        
        if self.right_board_var.get() not in self.board_configs and config_names:
            self.right_board_var.set(config_names[0])
    
    def load_config_file(self, side):
        """Load a config file from disk"""
        file_path = filedialog.askopenfilename(
            title=f"Load Configuration for {side.capitalize()} Board",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialdir=self.config_dir
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'r') as f:
                config = json.load(f)
            
            # Add to configurations
            name = os.path.basename(file_path)
            self.board_configs[name] = config
            
            # Update dropdowns
            self.update_dropdown_values()
            
            # Set the selected board
            if side == "left":
                self.left_board_var.set(name)
            else:
                self.right_board_var.set(name)
            
            # Redraw the boards
            self.redraw_boards()
            
            messagebox.showinfo("Load Successful", f"Loaded configuration from {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load configuration: {str(e)}")
    
    def export_config(self):
        """Export the current active configuration to a file"""
        # Determine which config to export
        config_name = self.left_board_var.get()
        if config_name not in self.board_configs:
            messagebox.showerror("Error", "No configuration selected")
            return
        
        config = self.board_configs[config_name]
        
        # Get file path
        file_path = filedialog.asksaveasfilename(
            title="Export Configuration",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")],
            initialfile=config_name if not config_name == "Default" else "custom_config.json",
            initialdir=self.config_dir
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            messagebox.showinfo("Export Successful", f"Configuration exported to {file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export configuration: {str(e)}")
    
    def edit_config(self):
        """Open a dialog to edit the current configuration"""
        # Get selected config
        config_name = self.left_board_var.get()
        if config_name not in self.board_configs:
            messagebox.showerror("Error", "No configuration selected")
            return
        
        config = self.board_configs[config_name]
        
        # Create a new top-level window
        edit_window = tk.Toplevel(self.root)
        edit_window.title(f"Edit Configuration: {config_name}")
        edit_window.geometry("600x800")
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(edit_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs for snakes and ladders
        snakes_frame = ttk.Frame(notebook, padding=10)
        ladders_frame = ttk.Frame(notebook, padding=10)
        
        notebook.add(snakes_frame, text="Snakes")
        notebook.add(ladders_frame, text="Ladders")
        
        # Create snake editor
        self.create_entity_editor(snakes_frame, "Snakes", config.get("snakes", {}))
        
        # Create ladder editor
        self.create_entity_editor(ladders_frame, "Ladders", config.get("ladders", {}))
        
        # Buttons at bottom
        button_frame = ttk.Frame(edit_window, padding=10)
        button_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        ttk.Button(button_frame, text="Save Changes", command=lambda: self.save_config_changes(edit_window, config_name)).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=edit_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def create_entity_editor(self, parent, entity_type, entity_data):
        """Create an editor for snakes or ladders"""
        # Frame with scrollable listbox of entities
        list_frame = ttk.LabelFrame(parent, text=f"{entity_type} List")
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create listbox with scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, width=25, height=20)
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar.config(command=listbox.yview)
        
        # Populate listbox
        for start, end in entity_data.items():
            listbox.insert(tk.END, f"Position {start} → {end}")
        
        # Editor frame for adding/modifying entities
        editor_frame = ttk.LabelFrame(parent, text=f"Edit {entity_type}")
        editor_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Input fields for start and end positions
        ttk.Label(editor_frame, text="Start Position:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        start_var = tk.StringVar()
        start_entry = ttk.Entry(editor_frame, textvariable=start_var, width=10)
        start_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(editor_frame, text="End Position:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        end_var = tk.StringVar()
        end_entry = ttk.Entry(editor_frame, textvariable=end_var, width=10)
        end_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Buttons for add, update, remove
        btn_frame = ttk.Frame(editor_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add", command=lambda: self.add_entity(entity_type, start_var, end_var, listbox, entity_data)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update", command=lambda: self.update_entity(entity_type, start_var, end_var, listbox, entity_data)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Remove", command=lambda: self.remove_entity(entity_type, listbox, entity_data)).pack(side=tk.LEFT, padx=5)
        
        # Selection event for listbox
        listbox.bind('<<ListboxSelect>>', lambda e: self.select_entity(entity_type, listbox, start_var, end_var, entity_data))
        
        # Store references to these widgets
        parent.listbox = listbox
        parent.entity_data = entity_data
    
    def select_entity(self, entity_type, listbox, start_var, end_var, entity_data):
        """Handle selection of an entity in the listbox"""
        selection = listbox.curselection()
        if not selection:
            return
        
        # Get selected text
        text = listbox.get(selection[0])
        
        # Parse start position
        try:
            # Text format is "Position X → Y"
            parts = text.split("→")
            start = parts[0].replace("Position", "").strip()
            end = parts[1].strip()
            
            # Set the entry fields
            start_var.set(start)
            end_var.set(end)
        except Exception as e:
            print(f"Error parsing selection: {e}")
    
    def add_entity(self, entity_type, start_var, end_var, listbox, entity_data):
        """Add a new entity (snake or ladder)"""
        try:
            start = start_var.get().strip()
            end = end_var.get().strip()
            
            # Validate
            if not start.isdigit() or not end.isdigit():
                messagebox.showerror("Error", "Positions must be numbers")
                return
            
            # Add to entity data
            entity_data[start] = int(end)
            
            # Update listbox
            listbox.delete(0, tk.END)
            for s, e in entity_data.items():
                listbox.insert(tk.END, f"Position {s} → {e}")
            
            # Clear entry fields
            start_var.set("")
            end_var.set("")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add {entity_type.lower()[:-1]}: {str(e)}")
    
    def update_entity(self, entity_type, start_var, end_var, listbox, entity_data):
        """Update an existing entity"""
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", f"Please select a {entity_type.lower()[:-1]} to update")
            return
        
        try:
            start = start_var.get().strip()
            end = end_var.get().strip()
            
            # Validate
            if not start.isdigit() or not end.isdigit():
                messagebox.showerror("Error", "Positions must be numbers")
                return
            
            # Update entity data
            entity_data[start] = int(end)
            
            # Update listbox
            listbox.delete(0, tk.END)
            for s, e in entity_data.items():
                listbox.insert(tk.END, f"Position {s} → {e}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update {entity_type.lower()[:-1]}: {str(e)}")
    
    def remove_entity(self, entity_type, listbox, entity_data):
        """Remove an entity"""
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", f"Please select a {entity_type.lower()[:-1]} to remove")
            return
        
        try:
            # Get selected text
            text = listbox.get(selection[0])
            
            # Parse start position
            parts = text.split("→")
            start = parts[0].replace("Position", "").strip()
            
            # Remove from entity data
            if start in entity_data:
                del entity_data[start]
            
            # Update listbox
            listbox.delete(0, tk.END)
            for s, e in entity_data.items():
                listbox.insert(tk.END, f"Position {s} → {e}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to remove {entity_type.lower()[:-1]}: {str(e)}")
    
    def save_config_changes(self, edit_window, config_name):
        """Save changes made in the editor"""
        # Get the frames from the notebook
        for child in edit_window.winfo_children():
            if isinstance(child, ttk.Notebook):
                notebook = child
                break
        else:
            messagebox.showerror("Error", "Could not find notebook")
            return
        
        # Get data from tabs
        snakes_frame = notebook.winfo_children()[0]
        ladders_frame = notebook.winfo_children()[1]
        
        try:
            # Create updated config
            updated_config = self.board_configs[config_name].copy()
            
            # Update with new entity data
            updated_config["snakes"] = {str(k): int(v) for k, v in snakes_frame.entity_data.items()}
            updated_config["ladders"] = {str(k): int(v) for k, v in ladders_frame.entity_data.items()}
            
            # Apply changes
            self.board_configs[config_name] = updated_config
            
            # Close the window
            edit_window.destroy()
            
            # Redraw
            self.redraw_boards()
            
            messagebox.showinfo("Success", "Configuration updated successfully")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save changes: {str(e)}")
    
    def get_position_coordinates(self, position, canvas_width, canvas_height):
        """Convert a board position (1-100) to canvas coordinates."""
        position = int(position)
        
        # Calculate size to fit the canvas
        size = min(canvas_width, canvas_height) - 20
        square_size = size // self.grid_size
        
        # The key is to exactly match the pygame board's coordinate system
        # In pygame, position 1 is at bottom right and numbers snake upward
        
        # Calculate row and column
        row = 9 - ((position - 1) // 10)  # Row 9 is at the bottom (position 1-10)
        
        # Calculate column based on row (serpentine pattern)
        if (9 - row) % 2 == 0:  # Even rows (from bottom: 0,2,4,6,8)
            col = 9 - ((position - 1) % 10)  # Right to left
        else:  # Odd rows (from bottom: 1,3,5,7,9)
            col = (position - 1) % 10  # Left to right
        
        # Center the board
        x_offset = (canvas_width - size) // 2
        y_offset = (canvas_height - size) // 2
        
        # Calculate pixel coordinates
        x = col * square_size + square_size // 2 + x_offset
        y = row * square_size + square_size // 2 + y_offset
        
        return x, y, square_size
    
    def calculate_differences(self, left_config, right_config):
        """Calculate differences between two board configurations."""
        try:
            left_snakes = {int(k): int(v) for k, v in left_config.get("snakes", {}).items()}
            left_ladders = {int(k): int(v) for k, v in left_config.get("ladders", {}).items()}
            
            right_snakes = {int(k): int(v) for k, v in right_config.get("snakes", {}).items()}
            right_ladders = {int(k): int(v) for k, v in right_config.get("ladders", {}).items()}
            
            differences = {
                "snakes": {
                    "added": {},
                    "removed": {},
                    "modified": {}
                },
                "ladders": {
                    "added": {},
                    "removed": {},
                    "modified": {}
                }
            }
            
            # Find added/modified snakes (right board has them, left doesn't or different)
            for start, end in right_snakes.items():
                if start not in left_snakes:
                    differences["snakes"]["added"][start] = end
                elif left_snakes[start] != end:
                    differences["snakes"]["modified"][start] = {
                        "left_end": left_snakes[start],
                        "right_end": end
                    }
            
            # Find removed snakes (left board has them, right doesn't)
            for start, end in left_snakes.items():
                if start not in right_snakes:
                    differences["snakes"]["removed"][start] = end
            
            # Find added/modified ladders
            for start, end in right_ladders.items():
                if start not in left_ladders:
                    differences["ladders"]["added"][start] = end
                elif left_ladders[start] != end:
                    differences["ladders"]["modified"][start] = {
                        "left_end": left_ladders[start],
                        "right_end": end
                    }
            
            # Find removed ladders
            for start, end in left_ladders.items():
                if start not in right_ladders:
                    differences["ladders"]["removed"][start] = end
            
            return differences
        except Exception as e:
            print(f"Error calculating differences: {e}")
            traceback.print_exc()
            return {
                "snakes": {"added": {}, "removed": {}, "modified": {}},
                "ladders": {"added": {}, "removed": {}, "modified": {}}
            }
    
    def draw_board(self, canvas, config, highlight_diffs=False, is_right_board=False, diffs=None):
        """Draw a board on the canvas."""
        try:
            # Clear the canvas
            canvas.delete("all")
            
            # Get board dimensions
            canvas_width = canvas.winfo_width()
            canvas_height = canvas.winfo_height()
            
            # Make sure we have valid dimensions
            if canvas_width < 50 or canvas_height < 50:
                canvas.create_text(10, 10, text="Canvas too small to render", anchor="nw")
                return
            
            # Draw grid lines
            size = min(canvas_width, canvas_height) - 20
            square_size = size // self.grid_size
            
            # Center the board
            x_offset = (canvas_width - size) // 2
            y_offset = (canvas_height - size) // 2
            
            # Draw the grid
            for i in range(self.grid_size + 1):
                # Vertical lines
                canvas.create_line(x_offset + i * square_size, y_offset, 
                                   x_offset + i * square_size, y_offset + size, 
                                   fill="black")
                # Horizontal lines
                canvas.create_line(x_offset, y_offset + i * square_size, 
                                   x_offset + size, y_offset + i * square_size, 
                                   fill="black")
            
            # Fill cells with alternating colors
            for i in range(self.grid_size):
                for j in range(self.grid_size):
                    # Calculate position number
                    if i % 2 == 0:  # Even rows go left to right
                        pos = (self.grid_size - i - 1) * self.grid_size + j + 1
                    else:  # Odd rows go right to left
                        pos = (self.grid_size - i) * self.grid_size - j
                    
                    # Calculate cell coordinates
                    cell_x = x_offset + j * square_size
                    cell_y = y_offset + i * square_size
                    
                    # Alternate colors
                    color = "#E8E8E8" if (i + j) % 2 == 0 else "#FFFFFF"
                    
                    # Draw cell background
                    canvas.create_rectangle(cell_x, cell_y, 
                                            cell_x + square_size, cell_y + square_size, 
                                            fill=color, outline="")
                    
                    # Draw position number
                    if self.show_positions_var.get():
                        canvas.create_text(cell_x + square_size // 2, cell_y + square_size // 2, 
                                          text=str(pos), font=("Arial", 10))
            
            # Draw snakes
            if self.show_snakes_var.get():
                # Convert string keys to integers
                snakes = {int(k): int(v) for k, v in config.get("snakes", {}).items()}
                
                for start, end in snakes.items():
                    start_x, start_y, _ = self.get_position_coordinates(start, canvas_width, canvas_height)
                    end_x, end_y, _ = self.get_position_coordinates(end, canvas_width, canvas_height)
    
                    # Determine color based on differences
                    color = "#9370DB"  # Default purple for snakes
                    
                    if highlight_diffs and diffs:
                        if is_right_board and start in diffs["snakes"]["added"]:
                            color = "#00FF00"  # Green for added in right board
                        elif not is_right_board and start in diffs["snakes"]["removed"]:
                            color = "#FF0000"  # Red for removed from right board
                        elif start in diffs["snakes"]["modified"]:
                            color = "#FFA500"  # Orange for modified
                    
                    # Draw snake line
                    canvas.create_line(start_x, start_y, end_x, end_y, 
                                        fill=color, width=3, arrow=tk.LAST)  # Change to LAST
                        
                    # Draw snake head
                    canvas.create_oval(start_x - 5, start_y - 5, 
                                    start_x + 5, start_y + 5, 
                                    fill=color, outline=color)
            
            # Draw ladders
            if self.show_ladders_var.get():
                # Convert string keys to integers
                ladders = {int(k): int(v) for k, v in config.get("ladders", {}).items()}
                
                for start, end in ladders.items():
                    start_x, start_y, _ = self.get_position_coordinates(start, canvas_width, canvas_height)
                    end_x, end_y, _ = self.get_position_coordinates(end, canvas_width, canvas_height)
                    
                    # Determine color based on differences
                    color = "#228B22"  # Default green for ladders
                    
                    if highlight_diffs and diffs:
                        if is_right_board and start in diffs["ladders"]["added"]:
                            color = "#00FF00"  # Bright green for added in right board
                        elif not is_right_board and start in diffs["ladders"]["removed"]:
                            color = "#FF0000"  # Red for removed from right board
                        elif start in diffs["ladders"]["modified"]:
                            color = "#FFA500"  # Orange for modified
                    
                    # Draw ladder line
                    canvas.create_line(start_x, start_y, end_x, end_y, 
                                      fill=color, width=3, arrow=tk.LAST)
                    
                    # Draw ladder base
                    canvas.create_oval(start_x - 5, start_y - 5, 
                                      start_x + 5, start_y + 5, 
                                      fill=color, outline=color)
        except Exception as e:
            print(f"Error drawing board: {e}")
            traceback.print_exc()
            canvas.create_text(canvas_width // 2, canvas_height // 2, 
                              text=f"Error drawing board:\n{str(e)}", 
                              fill="red", justify=tk.CENTER)
    
    def update_diff_text(self, diffs):
        """Update the text widget with differences."""
        self.diff_text.delete(1.0, tk.END)
        
        total_diffs = (
            len(diffs["snakes"]["added"]) +
            len(diffs["snakes"]["removed"]) +
            len(diffs["snakes"]["modified"]) +
            len(diffs["ladders"]["added"]) +
            len(diffs["ladders"]["removed"]) +
            len(diffs["ladders"]["modified"])
        )
        
        self.diff_text.insert(tk.END, f"Total differences: {total_diffs}\n\n")
        
        # Snake differences
        self.diff_text.insert(tk.END, "SNAKES\n", "header")
        
        # Added snakes
        if diffs["snakes"]["added"]:
            self.diff_text.insert(tk.END, "Added:\n", "subheader")
            for start, end in diffs["snakes"]["added"].items():
                self.diff_text.insert(tk.END, f"  Position {start} → {end}\n", "added")
        
        # Removed snakes
        if diffs["snakes"]["removed"]:
            self.diff_text.insert(tk.END, "Removed:\n", "subheader")
            for start, end in diffs["snakes"]["removed"].items():
                self.diff_text.insert(tk.END, f"  Position {start} → {end}\n", "removed")
        
        # Modified snakes
        if diffs["snakes"]["modified"]:
            self.diff_text.insert(tk.END, "Modified:\n", "subheader")
            for start, data in diffs["snakes"]["modified"].items():
                self.diff_text.insert(tk.END, f"  Position {start}: {data['left_end']} → {data['right_end']}\n", "modified")
        
        self.diff_text.insert(tk.END, "\n")
        
        # Ladder differences
        self.diff_text.insert(tk.END, "LADDERS\n", "header")
        
        # Added ladders
        if diffs["ladders"]["added"]:
            self.diff_text.insert(tk.END, "Added:\n", "subheader")
            for start, end in diffs["ladders"]["added"].items():
                self.diff_text.insert(tk.END, f"  Position {start} → {end}\n", "added")
        
        # Removed ladders
        if diffs["ladders"]["removed"]:
            self.diff_text.insert(tk.END, "Removed:\n", "subheader")
            for start, end in diffs["ladders"]["removed"].items():
                self.diff_text.insert(tk.END, f"  Position {start} → {end}\n", "removed")
        
        # Modified ladders
        if diffs["ladders"]["modified"]:
            self.diff_text.insert(tk.END, "Modified:\n", "subheader")
            for start, data in diffs["ladders"]["modified"].items():
                self.diff_text.insert(tk.END, f"  Position {start}: {data['left_end']} → {data['right_end']}\n", "modified")
        
        # Configure text tags
        self.diff_text.tag_configure("header", font=("Arial", 12, "bold"))
        self.diff_text.tag_configure("subheader", font=("Arial", 10, "bold"))
        self.diff_text.tag_configure("added", foreground="#008000")
        self.diff_text.tag_configure("removed", foreground="#FF0000")
        self.diff_text.tag_configure("modified", foreground="#FFA500")
    
    def redraw_boards(self, event=None):
        """Redraw both boards with current settings."""
        if not hasattr(self, 'left_canvas') or not hasattr(self, 'right_canvas'):
            return
        
        # Make sure the canvases are ready
        self.root.update_idletasks()
        
        # Log canvas dimensions for debugging
        canvas_width = self.left_canvas.winfo_width()
        canvas_height = self.left_canvas.winfo_height()
        if canvas_width < 50 or canvas_height < 50:
            print(f"Canvas dimensions too small: {canvas_width}x{canvas_height}")
            self.root.after(100, self.redraw_boards)  # Try again shortly
            return
        
        # Get selected board configurations
        left_board_name = self.left_board_var.get()
        right_board_name = self.right_board_var.get()
        
        left_config = self.board_configs.get(left_board_name, {})
        right_config = self.board_configs.get(right_board_name, {})
        
        if not left_config or not right_config:
            print("One or both board configurations not found")
            print(f"Left: {left_board_name} -> {left_config}")
            print(f"Right: {right_board_name} -> {right_config}")
            return
        
        # Update frame titles
        self.left_frame.config(text=f"Left: {left_board_name}")
        self.right_frame.config(text=f"Right: {right_board_name}")
        
        try:
            # Calculate differences
            diffs = self.calculate_differences(left_config, right_config)
            
            # Update differences text
            self.update_diff_text(diffs)
            
            # Draw boards
            highlight_diffs = self.highlight_diffs_var.get()
            self.draw_board(self.left_canvas, left_config, highlight_diffs, False, diffs)
            self.draw_board(self.right_canvas, right_config, highlight_diffs, True, diffs)
        except Exception as e:
            print(f"Error in redraw_boards: {e}")
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to redraw boards: {str(e)}")


def main():
    root = tk.Tk()
    app = ConfigBoardVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()