"""Tkinter-based GUI for the OpenFOAM Configuration Tool.

This module provides a visual interface for viewing and editing YAML configuration
files, leveraging the underlying logic from main.py.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any, Dict, List, Optional, Union

from main import ConfigManager


class ConfigEditorApp:
    """Main GUI application class.

    Attributes:
        root (tk.Tk): The root tkinter window.
        manager (ConfigManager): The configuration manager instance.
        current_file (Optional[str]): Path to the currently loaded file.
        tree (ttk.Treeview): The treeview widget displaying key-value pairs.
    """

    def __init__(self, root: tk.Tk) -> None:
        """Initializes the ConfigEditorApp.

        Args:
            root: The root tkinter window.
        """
        self.root = root
        self.root.title("OpenFOAM Config Tool")
        self.root.geometry("800x600")

        self.manager = ConfigManager()
        self.current_file: Optional[str] = None

        # Main Layout
        self.create_widgets()

    def create_widgets(self) -> None:
        """Creates and arranges the GUI widgets."""
        # Top Bar
        top_frame = tk.Frame(self.root, pady=10)
        top_frame.pack(fill=tk.X, padx=10)

        self.load_btn = tk.Button(
            top_frame, text="Load YAML File", command=self.load_file
        )
        self.load_btn.pack(side=tk.LEFT)

        self.save_btn = tk.Button(
            top_frame,
            text="Save Changes",
            command=self.save_file,
            state=tk.DISABLED
        )
        self.save_btn.pack(side=tk.LEFT, padx=10)

        self.file_label = tk.Label(top_frame, text="No file loaded", fg="gray")
        self.file_label.pack(side=tk.LEFT, padx=10)

        # Content Area (Treeview)
        self.tree_frame = tk.Frame(self.root)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(
            self.tree_frame, columns=("Value",), selectmode="browse"
        )
        self.tree.heading("#0", text="Key / Property", anchor=tk.W)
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
        """Opens a file dialog to select and load a YAML file."""
        filename = filedialog.askopenfilename(
            initialdir=os.getcwd(),
            title="Select Configuration File",
            filetypes=(("YAML files", "*.yaml *.yml"), ("All files", "*.*"))
        )

        if filename:
            try:
                self.manager.load(filename)
                self.current_file = filename
                self.file_label.config(text=filename, fg="black")
                self.save_btn.config(state=tk.NORMAL)
                self.refresh_tree()
                self.status.config(text=f"Loaded {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {e}")

    def refresh_tree(self) -> None:
        """Clears and repopulates the Treeview with current config data."""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Populate
        if self.manager.config_data is not None:
            self._insert_node("", self.manager.config_data)

    def _insert_node(
        self, parent: str, data: Union[Dict[str, Any], List[Any], Any]
    ) -> None:
        """Recursively inserts data into the Treeview.

        Args:
            parent: The ID of the parent node in the Treeview.
            data: The data structure (dict, list, or value) to insert.
        """
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, (dict, list)):
                    node = self.tree.insert(parent, "end", text=key, open=True)
                    self._insert_node(node, value)
                else:
                    self.tree.insert(
                        parent, "end", text=key, values=(str(value),)
                    )
        elif isinstance(data, list):
            for i, item in enumerate(data):
                text = f"[{i}]"
                if isinstance(item, (dict, list)):
                    node = self.tree.insert(parent, "end", text=text, open=True)
                    self._insert_node(node, item)
                else:
                    self.tree.insert(
                        parent, "end", text=text, values=(str(item),)
                    )

    def on_double_click(self, event: tk.Event) -> None:
        """Handles double-click events on Treeview items to trigger editing.

        Args:
            event: The mouse event.
        """
        item_id = self.tree.identify_row(event.y)
        if not item_id:
            return

        col = self.tree.identify_column(event.x)
        if col == '#1':  # Value column
            item_text = self.tree.item(item_id, "text")
            current_val = self.tree.item(item_id, "values")

            if not current_val:
                # It's a parent node, ignore
                return

            self.popup_editor(item_id, item_text, current_val[0])

    def popup_editor(self, item_id: str, key: str, current_value: str) -> None:
        """Creates a popup window to edit a specific value.

        Args:
            item_id: The Treeview item ID.
            key: The key/label of the item being edited.
            current_value: The current value of the item.
        """
        popup = tk.Toplevel(self.root)
        popup.title(f"Edit {key}")
        popup.geometry("300x120")

        tk.Label(popup, text=f"New value for '{key}':").pack(pady=5)

        entry = tk.Entry(popup)
        entry.insert(0, current_value)
        entry.pack(pady=5, padx=10, fill=tk.X)
        entry.focus_set()

        def confirm() -> None:
            new_val = entry.get()
            full_path = self.get_full_path(item_id)

            try:
                self.manager.set(full_path, new_val)

                # Re-reading the value from manager ensures type conversion happened
                updated_val = self.manager.get(full_path)
                self.tree.item(item_id, values=(str(updated_val),))

                popup.destroy()
                self.status.config(text=f"Updated {key}")
            except Exception as e:
                messagebox.showerror("Update Error", str(e))

        tk.Button(popup, text="OK", command=confirm).pack(pady=10)
        popup.bind('<Return>', lambda e: confirm())

    def get_full_path(self, item_id: str) -> str:
        """Reconstructs the dot-separated key path from the Treeview item.

        Args:
            item_id: The ID of the leaf node in the Treeview.

        Returns:
            The reconstructed dot-notation path string.
        """
        path = []
        cur = item_id
        while cur:
            text = self.tree.item(cur, "text")
            path.insert(0, text)
            cur = self.tree.parent(cur)

        return ".".join(path)

    def save_file(self) -> None:
        """Saves the current configuration to the file."""
        if self.current_file:
            try:
                self.manager.save()
                messagebox.showinfo("Success", f"Saved to {self.current_file}")
            except Exception as e:
                messagebox.showerror("Save Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = ConfigEditorApp(root)
    root.mainloop()

