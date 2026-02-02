"""Utilities for YAML parsing and General Tree management.

This module provides the TreeHelper class to build trees from YAML,
serialize trees to YAML, and perform add/delete/print operations.
"""

from typing import Any, Optional, Dict, Union
from ruamel.yaml import YAML
from node import Node

class TreeHelper:
    """Helper class to manage Node operations and YAML persistence."""

    def __init__(self):
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.root: Optional[Node] = None

    def build_tree_from_yaml(self, filepath: str) -> None:
        """Parses a YAML file and builds the Node tree structure."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = self.yaml.load(f) or {}

        self.root = Node(name="root")
        self._parse_recursive(self.root, data)

    def _parse_recursive(self, parent_node: Node, data: Any) -> None:
        """Recursively parses dictionary/list data into child Nodes."""
        if isinstance(data, dict):
            for key, val in data.items():
                child = Node(name=str(key))
                parent_node.add_child(child)
                self._parse_recursive(child, val)
        elif isinstance(data, list):
            for i, item in enumerate(data):
                child = Node(name=str(i))
                parent_node.add_child(child)
                self._parse_recursive(child, item)
        else:
            # Leaf value
            parent_node.value = data

    def tree_to_yaml(self, filepath: str) -> None:
        """Serializes the Node tree back to a YAML file."""
        if not self.root:
            raise RuntimeError("Tree is empty.")

        data = self._reconstruct_recursive(self.root)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            self.yaml.dump(data, f)

    def _reconstruct_recursive(self, node: Node) -> Any:
        """Recursively rebuilds the python dict/list structure from Nodes."""
        if node.value is not None:
            return node.value

        # Determine if we should rebuild as list or dict
        is_list = True
        if not node.children:
            return {} 

        for i, child in enumerate(node.children):
            try:
                if int(child.name) != i:
                    is_list = False
                    break
            except ValueError:
                is_list = False
                break
        
        if is_list:
            result_list = []
            for child in node.children:
                result_list.append(self._reconstruct_recursive(child))
            return result_list
        else:
            result_dict = {}
            for child in node.children:
                result_dict[child.name] = self._reconstruct_recursive(child)
            return result_dict

    def find_node(self, path: str) -> Optional[Node]:
        """Finds a node by dot-separated path (e.g. 'section.subsection.key')."""
        if not self.root:
            return None
        
        current = self.root
        if not path:
            return current

        keys = path.split('.')
        for key in keys:
            current = current.get_child(key)
            if not current:
                return None
        return current

    def add_node(self, path: str, value: Any) -> None:
        """Adds a new node (child) at the specified path."""
        keys = path.split('.')
        new_name = keys[-1]
        parent_path = '.'.join(keys[:-1])

        if not parent_path:
            parent = self.root
        else:
            parent = self.find_node(parent_path)

        if not parent:
            raise ValueError(f"Parent path '{parent_path}' does not exist.")
        
        if parent.get_child(new_name):
            raise ValueError(f"Node '{new_name}' already exists.")
        
        new_node = Node(name=new_name, value=value)
        parent.add_child(new_node)

    def delete_node(self, path: str) -> None:
        """Deletes a node at the specified path."""
        keys = path.split('.')
        name_to_delete = keys[-1]
        parent_path = '.'.join(keys[:-1])

        if not parent_path:
            parent = self.root
        else:
            parent = self.find_node(parent_path)

        if not parent:
            raise ValueError(f"Parent path '{parent_path}' not found.")

        if not parent.delete_child(name_to_delete):
            raise ValueError(f"Node '{name_to_delete}' not found.")

    def edit_node(self, path: str, value: Any) -> None:
        """Edits the value of an existing node."""
        node = self.find_node(path)
        if not node:
             raise ValueError(f"Node '{path}' not found.")
        node.value = value

    def print_tree(self, node: Optional[Node] = None, indent: str = "", is_last: bool = True) -> None:
        """Recursively prints the General Tree structure."""
        if node is None:
            node = self.root
            if not node:
                print("Empty Tree")
                return

        marker = "└── " if is_last else "├── "
        label = f"{marker}{node.name}"
        if node.value is not None:
            label += f": {node.value}"
        
        print(indent + label)
        
        indent += "    " if is_last else "│   "
        
        count = len(node.children)
        for i, child in enumerate(node.children):
            self.print_tree(child, indent, i == count - 1)
