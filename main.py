"""Core logic and CLI for the OpenFOAM Configuration Tool.

This module now uses a Tree Data Structure (via utils.py) to manipulate
YAML configurations, satisfying FOSSEE Task 1 requirements.
"""

import argparse
import sys
from typing import Union

from utils import TreeHelper


def autodetect_type(value: str) -> Union[int, float, bool, str]:
    """Infers the data type from the string representation."""
    value = str(value).strip()

    # Boolean
    if value.lower() == 'true':
        return True
    if value.lower() == 'false':
        return False

    # Integer
    try:
        return int(value)
    except ValueError:
        pass

    # Float
    try:
        return float(value)
    except ValueError:
        pass

    # String (default)
    return value


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="OpenFOAM YAML Tree Manager (FOSSEE 2026)"
    )
    parser.add_argument("file", help="Path to the YAML configuration file")
    
    # Task 1 specific operations
    parser.add_argument("--print-tree", action="store_true", help="Visualize the config tree")
    
    parser.add_argument("--add-node", metavar="PATH", help="Add a new node (e.g. 'root.new_child')")
    parser.add_argument("--val", metavar="VALUE", help="Value for the node (used with --add-node or --edit-node)")
    
    parser.add_argument("--delete-node", metavar="PATH", help="Delete a node (e.g. 'root.child')")
    
    parser.add_argument("--edit-node", metavar="PATH", help="Edit an existing node's value")

    args = parser.parse_args()

    manager = TreeHelper()

    try:
        manager.build_tree_from_yaml(args.file)

        if args.print_tree:
            manager.print_tree()

        elif args.add_node:
            if args.val is None:
                print("Error: --val is required when adding a node.")
                sys.exit(1)
            
            value = autodetect_type(args.val)
            manager.add_node(args.add_node, value)
            manager.tree_to_yaml(args.file)
            print(f"Added node '{args.add_node}' with value '{value}'")

        elif args.delete_node:
            manager.delete_node(args.delete_node)
            manager.tree_to_yaml(args.file)
            print(f"Deleted node '{args.delete_node}'")

        elif args.edit_node:
            if args.val is None:
                print("Error: --val is required when editing a node.")
                sys.exit(1)
            
            value = autodetect_type(args.val)
            manager.edit_node(args.edit_node, value)
            manager.tree_to_yaml(args.file)
            print(f"Updated node '{args.edit_node}' to '{value}'")

        else:
            # Default: Print tree if no other action? Or help?
            # Let's default to printing tree to confirm load.
            manager.print_tree()

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
