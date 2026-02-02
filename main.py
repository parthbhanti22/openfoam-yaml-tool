"""Core logic and CLI for the OpenFOAM Configuration Tool.

This module handles parsing YAML configuration files using ruamel.yaml to preserve
comments and structure. It provides a CLI interface for getting and setting values.
"""

import argparse
import os
import sys
from typing import Any, Dict, Optional, Union

from ruamel.yaml import YAML


class ConfigManager:
    """Manages loading, modifying, and saving YAML configurations.

    Attributes:
        yaml (YAML): The ruamel.yaml instance configured for round-trip loading.
        config_data (Optional[Union[Dict, list]]): The loaded configuration data.
        filepath (Optional[str]): The path to the currently loaded file.
    """

    def __init__(self) -> None:
        """Initializes the ConfigManager with default YAML settings."""
        self.yaml = YAML()
        self.yaml.preserve_quotes = True
        self.config_data: Optional[Union[Dict[str, Any], list]] = None
        self.filepath: Optional[str] = None

    def load(self, filepath: str) -> None:
        """Loads a YAML configuration file.

        Args:
            filepath: The absolute or relative path to the YAML file.

        Raises:
            FileNotFoundError: If the specified file does not exist.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Configuration file not found: {filepath}")

        self.filepath = filepath
        with open(filepath, 'r', encoding='utf-8') as f:
            self.config_data = self.yaml.load(f) or {}

    def get(self, key: str) -> Any:
        """Retrieves a value from the configuration using dot-notation.

        Args:
            key: A dot-separated string representing the path to the value
                 (e.g., 'simulation.gravity.y').

        Returns:
            The value associated with the key.

        Raises:
            RuntimeError: If no configuration is loaded.
            KeyError: If the key is not found in the configuration.
        """
        if self.config_data is None:
            raise RuntimeError("No configuration loaded.")

        keys = key.split('.')
        data = self.config_data
        for k in keys:
            if isinstance(data, dict) and k in data:
                data = data[k]
            else:
                raise KeyError(f"Key '{key}' not found in configuration.")
        return data

    def set(self, key: str, value: str) -> None:
        """Sets a value in the configuration, inferring the type.

        Args:
            key: A dot-separated string representing the path to the value.
            value: The string value to set. It will be converted to int, float,
                   or bool if applicable.

        Raises:
            RuntimeError: If no configuration is loaded.
            TypeError: If a key in the path exists but is not a container.
        """
        if self.config_data is None:
            raise RuntimeError("No configuration loaded.")

        keys = key.split('.')
        data = self.config_data

        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in data:
                data[k] = {}  # Create nested dict if it doesn't exist
            data = data[k]
            if not isinstance(data, dict):
                raise TypeError(
                    f"Key '{k}' is not a dictionary, cannot contain sub-keys."
                )

        target_key = keys[-1]
        typed_value = self._autodetect_type(value)
        data[target_key] = typed_value

    def save(self, filepath: Optional[str] = None) -> None:
        """Saves the configuration back to a file.

        Args:
            filepath: Optional path to save the file to. If not provided,
                      uses the path from the load() method.

        Raises:
            RuntimeError: If no file path is specified.
        """
        target_path = filepath or self.filepath
        if not target_path:
            raise RuntimeError("No file path specified for saving.")

        with open(target_path, 'w', encoding='utf-8') as f:
            self.yaml.dump(self.config_data, f)

    def _autodetect_type(self, value: str) -> Union[int, float, bool, str]:
        """Infers the data type from the string representation.

        Args:
            value: The string input to parse.

        Returns:
            The value converted to bool, int, float, or kept as str.
        """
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
        description="OpenFOAM YAML Configuration Tool"
    )
    parser.add_argument("file", help="Path to the YAML configuration file")
    parser.add_argument(
        "--get", help="Get the value of a specific key (dot-separated)"
    )
    parser.add_argument(
        "--set", help="Set a value for a specific key (format: key=value)"
    )

    args = parser.parse_args()

    manager = ConfigManager()

    try:
        manager.load(args.file)

        if args.get:
            try:
                value = manager.get(args.get)
                print(value)
            except KeyError as e:
                print(f"Error: {e}")
                sys.exit(1)

        elif args.set:
            if '=' not in args.set:
                print("Error: --set format must be key=value")
                sys.exit(1)

            key, value = args.set.split('=', 1)
            manager.set(key, value)
            manager.save()
            print(f"Updated '{key}' to '{value}'")

        else:
            # Dump to stdout for verification
            manager.yaml.dump(manager.config_data, sys.stdout)

    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
