"""Node module for General Tree implementation.

This module defines the Node class which supports an N-ary tree structure
(any number of children), replacing any binary tree limitations.
"""

from typing import Any, List, Optional

class Node:
    """Represents a node in a General (N-ary) Tree.

    Attributes:
        name (str): The identifier for the node.
        value (Any): The data stored in the node (usually for leaf nodes).
        children (List[Node]): A list of child Node objects.
        parent (Optional[Node]): Reference to the parent node.
    """
    def __init__(self, name: str, value: Any = None, parent: Optional['Node'] = None):
        self.name = name
        self.value = value
        self.children: List['Node'] = []
        self.parent = parent

    def add_child(self, node: 'Node') -> None:
        """Adds a child node to this node's children list."""
        node.parent = self
        self.children.append(node)

    def delete_child(self, name: str) -> bool:
        """Removes a child node by its name.
        
        Args:
            name: The name of the child to remove.
            
        Returns:
            True if the child was found and removed, False otherwise.
        """
        for i, child in enumerate(self.children):
            if child.name == name:
                self.children.pop(i)
                return True
        return False

    def get_child(self, name: str) -> Optional['Node']:
        """Retrieves a specific child node by name."""
        for child in self.children:
            if child.name == name:
                return child
        return None

    def is_leaf(self) -> bool:
        """Returns True if the node has no children."""
        return len(self.children) == 0

    def __repr__(self) -> str:
        return f"Node(name='{self.name}', value={self.value}, children_count={len(self.children)})"
