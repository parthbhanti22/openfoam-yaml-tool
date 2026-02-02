"""Tkinter-based GUI for the OpenFOAM Configuration Tool.

This module visualizes the General Tree structure defined in utils.py
and allows editing of Node values.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from utils import TreeHelper
from node import Node


class ConfigEditorApp:
    """Main GUI application class.

    Attributes:
        root (tk.Tk): The root tkinter window.
        manager (TreeHelper): The tree manager instance.
        current_file (Optional[str]): Path to the currently loaded file.
        tree (ttk.Treeview): The treeview widget displaying nodes.
    """

    def __init__(self, root: tk.Tk) -> None:
        """Initializes the ConfigEditorApp."""
        self.root = root
        self.root.title("OpenFOAM Tree Editor (FOSSEE Task 1)")
        self.root.geometry("800x600")

        self.manager = TreeHelper()
        self.current_file: Optional[str] = None

        self.create_widgets()

    def create_widgets(self) -> None:
        """Creates and arranges the GUI widgets."""
        # Top Bar
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill=tk.X, padx=10)

        self.load_btn = tk.Button(
            top_frame, text="Load YAML", command=self.load_file
        )
        self.load_btn.pack(side=tk.LEFT)

        self.save_btn = tk.Button(
            top_frame,
            text="Save Changes",
            command=self.save_file,
            state=tk.DISABLED
        )
        self.save_btn.pack(side=tk.LEFT, padx=10)
        
        # Helper instructions
        lbl = tk.Label(top_frame, text="(Double-click to edit)", fg="blue")
        lbl.pack(side=tk.LEFT, padx=10)

        self.file_label = tk.Label(top_frame, text="No file loaded", fg="gray")
        self.file_label.pack(side=tk.LEFT, padx=10)

        # Content Area (Treeview)
        self.tree_frame = tk.Frame(self.root)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(
            self.tree_frame, columns=("Value",), selectmode="browse"
        )
        self.tree.heading("#0", text="Node Name", anchor=tk.W)
        self.tree.heading("Value", text="Value", anchor=tk.W)
        self.tree.column("#0", stretch=True)
        self.tree.column("Value", stretch=True)

        self.tree.bind("<Double-1>", self.on_double_click)

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            self.tree_frame, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Status Bar
        self.status = tk.Label(
            self.root, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W
        )
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

    def load_file(self) -> None:
        """Opens a file dialog to select and build the Tree from YAML."""
        filename = filedialog.askopenfilename(
            initialdir=os.getcwd(),
            title="Select Configuration File",
            filetypes=(("YAML files", "*.yaml *.yml"), ("All files", "*.*"))
        )

        if filename:
            try:
                self.manager.build_tree_from_yaml(filename)
                self.current_file = filename
                self.file_label.config(text=filename, fg="black")
                self.save_btn.config(state=tk.NORMAL)
                self.refresh_gui_tree()
                self.status.config(text=f"Loaded and built tree from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to build tree: {e}")

    def refresh_gui_tree(self) -> None:
        """Clears and repopulates the Treeview from the Node structure."""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Populate from Root. Since root is dummy, we iterate its children.
        if self.manager.root:
            for child in self.manager.root.children:
                self._insert_node("", child)

    def _insert_node(self, parent_id: str, node: Node) -> None:
        """Recursively inserts Nodes into the Treeview.

        Args:
            parent_id: The ID of the parent row in the Treeview.
            node: The Node object to insert.
        """
        # Determine display value
        display_val = str(node.value) if node.value is not None else ""
        
        # Insert current node
        item_id = self.tree.insert(
            parent_id, "end", text=node.name, values=(display_val,), open=True
        )
        
        # Recursively insert children
        for child in node.children:
            self._insert_node(item_id, child)

    def on_double_click(self, event: tk.Event) -> None:
        """Handles double-click events to edit Node values."""
        item_id = self.tree.identify_row(event.y)
        if not item_id:
            return

        col = self.tree.identify_column(event.x)
        if col == '#1':  # Value column
            item_text = self.tree.item(item_id, "text")
            
            # Reconstruct path to find the actual Node object
            # Note: The TreeView structure mirrors the Node structure exactly.
            path_str = self.get_full_path(item_id)
            
            # We need to find the node.
            # get_full_path returns "child1.child2".
            # tree_manager.find_node works with that.
            
            try:
                node = self.manager.find_node(path_str)
                if node and node.is_leaf():
                     # Only allow editing leaves? Or nodes with values?
                     # Our Node definition allows values even if it has children? 
                     # Usually configs have values OR children.
                     # Let's assume values are editable.
                     self.popup_editor(item_id, node)
            except Exception as e:
                print(f"Error finding node: {e}")


    def popup_editor(self, item_id: str, node: Node) -> None:
        """Creates a popup to edit the Node's value."""
        popup = tk.Toplevel(self.root)
        popup.title(f"Edit {node.name}")
        popup.geometry("300x120")

        tk.Label(popup, text=f"New value for '{node.name}':").pack(pady=5)

        entry = tk.Entry(popup)
        if node.value is not None:
            entry.insert(0, str(node.value))
        entry.pack(pady=5, padx=10, fill=tk.X)
        entry.focus_set()

        def confirm() -> None:
            new_val_str = entry.get()
            
            # Use main.py's autodetect logic? Or just simple try-parse here
            new_val = self._autodetect(new_val_str)
            
            node.value = new_val
            
            # Update GUI
            self.tree.item(item_id, values=(str(new_val),))
            
            popup.destroy()
            self.status.config(text=f"Updated Node {node.name}")

        tk.Button(popup, text="OK", command=confirm).pack(pady=10)
        popup.bind('<Return>', lambda e: confirm())
    
    def _autodetect(self, value: str):
        # Quick duplication of logic or import it.
        # Let's import it if we separate it, but for now safe duplicaton or string
        value = value.strip()
        if value.lower() == 'true': return True
        if value.lower() == 'false': return False
        try: return int(value)
        except: pass
        try: return float(value)
        except: pass
        return value

    def get_full_path(self, item_id: str) -> str:
        """Reconstructs the dot-separated path from the Treeview item."""
        path = []
        cur = item_id
        while cur:
            text = self.tree.item(cur, "text")
            path.insert(0, text)
            cur = self.tree.parent(cur)
        return ".".join(path)

    def save_file(self) -> None:
        """Triggers the TreeManager to reconstruct and save YAML."""
        if self.current_file:
            try:
                self.manager.tree_to_yaml(self.current_file)
                messagebox.showinfo("Success", f"Tree saved to {self.current_file}")
            except Exception as e:
                messagebox.showerror("Save Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = ConfigEditorApp(root)
    root.mainloop()

