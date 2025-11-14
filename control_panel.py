#!/usr/bin/env python3
import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
from typing import Dict, List, Any, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import our variant loader
from variant_loader import VariantLoader


class VisualizationControlPanel:
    """
    A GUI control panel for visualizing different game variants.
    """
    
    def __init__(self, root):
        """Initialize the control panel."""
        self.root = root
        self.root.title("Snakes and Ladders Control Panel")
        self.root.geometry("800x600")
        
        # Create variant loader
        self.loader = VariantLoader()
        
        # Set up the main frame
        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create the layout
        self.create_variant_list()
        self.create_variant_details()
        self.create_control_buttons()
        
        # Populate the variant list
        self.refresh_variants()
    
    def create_variant_list(self):
        """Create the variant list panel."""
        # Create frame
        list_frame = ttk.LabelFrame(self.main_frame, text="Available Variants")
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create treeview for variants
        columns = ("name", "timestamp")
        self.variant_tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        self.variant_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.variant_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.variant_tree.configure(yscrollcommand=scrollbar.set)
        
        # Set up columns
        self.variant_tree.heading("name", text="Variant Name")
        self.variant_tree.heading("timestamp", text="Created")
        self.variant_tree.column("name", width=150)
        self.variant_tree.column("timestamp", width=150)
        
        # Bind selection event
        self.variant_tree.bind("<<TreeviewSelect>>", self.on_variant_select)
    
    def create_variant_details(self):
        """Create the variant details panel."""
        # Create frame
        details_frame = ttk.LabelFrame(self.main_frame, text="Variant Details")
        details_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Variant info
        info_frame = ttk.Frame(details_frame)
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Name field
        ttk.Label(info_frame, text="Name:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.name_var = tk.StringVar()
        ttk.Label(info_frame, textvariable=self.name_var).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Timestamp field
        ttk.Label(info_frame, text="Created:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.timestamp_var = tk.StringVar()
        ttk.Label(info_frame, textvariable=self.timestamp_var).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # Description field
        ttk.Label(info_frame, text="Description:").grid(row=2, column=0, sticky=tk.NW, padx=5, pady=2)
        self.description_text = tk.Text(info_frame, wrap=tk.WORD, height=10, width=50)
        self.description_text.grid(row=2, column=1, sticky=tk.W, padx=5, pady=2)
        self.description_text.config(state=tk.DISABLED)
        
        # Snakes and ladders info
        self.snake_ladder_text = tk.Text(details_frame, wrap=tk.WORD, height=15, width=60)
        self.snake_ladder_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.snake_ladder_text.config(state=tk.DISABLED)
    
    def create_control_buttons(self):
        """Create the control buttons panel."""
        # Create frame
        control_frame = ttk.Frame(self.main_frame)
        control_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=5)
        
        # Player count selector
        ttk.Label(control_frame, text="Players:").pack(side=tk.LEFT, padx=5, pady=5)
        self.player_count = tk.IntVar(value=2)
        player_spinner = ttk.Spinbox(control_frame, from_=2, to=4, textvariable=self.player_count, width=5)
        player_spinner.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Visualization button
        self.visualize_button = ttk.Button(control_frame, text="Visualize Game", command=self.on_visualize)
        self.visualize_button.pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Refresh button
        refresh_button = ttk.Button(control_frame, text="Refresh Variants", command=self.refresh_variants)
        refresh_button.pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Compare button
        compare_button = ttk.Button(control_frame, text="Compare Boards", command=self.on_compare_boards)
        compare_button.pack(side=tk.RIGHT, padx=5, pady=5)
    
    def refresh_variants(self):
        """Refresh the list of available variants."""
        # Clear current items
        for item in self.variant_tree.get_children():
            self.variant_tree.delete(item)
        
        # Reload variants
        self.loader = VariantLoader()
        
        # Add variants to the list
        variant_info = self.loader.get_variant_display_info()
        for info in variant_info:
            # Format timestamp
            timestamp = info["timestamp"]
            if timestamp != "N/A" and timestamp != "Unknown":
                try:
                    import time
                    timestamp = time.strftime("%Y-%m-%d %H:%M", time.localtime(float(timestamp)))
                except (ValueError, TypeError):
                    pass
            
            self.variant_tree.insert("", tk.END, id=info["id"], values=(info["name"], timestamp))
    
    def on_variant_select(self, event):
        """Handle variant selection events."""
        # Get selected variant
        selection = self.variant_tree.selection()
        if not selection:
            return
        
        variant_id = selection[0]
        
        # Get variant info
        variants_info = self.loader.get_variant_display_info()
        selected_info = None
        for info in variants_info:
            if info["id"] == variant_id:
                selected_info = info
                break
        
        if not selected_info:
            return
        
        # Update details display
        self.name_var.set(selected_info["name"])
        self.timestamp_var.set(selected_info["timestamp"])
        
        # Update description
        self.description_text.config(state=tk.NORMAL)
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(tk.END, selected_info["description"])
        self.description_text.config(state=tk.DISABLED)
        
        # Get board info
        if variant_id in self.loader.variants:
            try:
                board_class = self.loader.variants[variant_id]
                board = board_class()
                
                snakes = board.get_snakes()
                ladders = board.get_ladders()
                
                # Update snakes and ladders display
                self.snake_ladder_text.config(state=tk.NORMAL)
                self.snake_ladder_text.delete(1.0, tk.END)
                
                self.snake_ladder_text.insert(tk.END, "SNAKES:\n", "header")
                for start, end in sorted(snakes.items()):
                    self.snake_ladder_text.insert(tk.END, f"  Position {start} → {end}\n", "snake")
                
                self.snake_ladder_text.insert(tk.END, "\nLADDERS:\n", "header")
                for start, end in sorted(ladders.items()):
                    self.snake_ladder_text.insert(tk.END, f"  Position {start} → {end}\n", "ladder")
                
                self.snake_ladder_text.config(state=tk.DISABLED)
                
                # Configure tags
                self.snake_ladder_text.tag_configure("header", font=("Arial", 12, "bold"))
                self.snake_ladder_text.tag_configure("snake", foreground="#9370DB")
                self.snake_ladder_text.tag_configure("ladder", foreground="#228B22")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load board: {str(e)}")
    
    def on_visualize(self):
        """Launch the game visualizer with the selected variant."""
        # Get selected variant
        selection = self.variant_tree.selection()
        if not selection:
            messagebox.showinfo("Select Variant", "Please select a variant to visualize")
            return
        
        variant_id = selection[0]
        num_players = self.player_count.get()
        
        # Run visualization in a separate thread to avoid blocking the GUI
        def run_visualization():
            try:
                self.loader.visualize_variant(variant_id, num_players)
            except Exception as e:
                messagebox.showerror("Visualization Error", str(e))
        
        threading.Thread(target=run_visualization).start()
    
    def on_compare_boards(self):
        """Launch the board comparison tool."""
        try:
            # Launch the board visualizer
            subprocess.Popen([sys.executable, "board_visualizer.py"])
        except Exception as e:
            messagebox.showerror("Error", f"Failed to launch board visualizer: {str(e)}")


def main():
    # Create the root window
    root = tk.Tk()
    
    # Create the control panel
    app = VisualizationControlPanel(root)
    
    # Start the main loop
    root.mainloop()


if __name__ == "__main__":
    main()