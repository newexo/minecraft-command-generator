"""Load Minecraft data from minecraft-data package."""

import json
import os

from minecraft_data.data import get_data_path

from mc_commands.item import Item


def _load_json(filename: str, version: str) -> object:
    """Load a JSON data file from the minecraft-data package for a version."""
    data_dir = get_data_path(version)
    path = os.path.join(data_dir, "pc", version, filename)
    with open(path) as f:
        return json.load(f)


def load_items_raw(version: str = "1.21.6") -> dict[str, dict]:
    """Load raw item data dictionaries for a Minecraft version.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Dictionary mapping item names to raw item data dictionaries.
    """
    return {item["name"]: item for item in _load_json("items.json", version)}


def load_items(version: str = "1.21.6") -> dict[str, Item]:
    """Load all items for a Minecraft version as Item models.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Dictionary mapping item names to Item objects.
    """
    return {name: Item(**data) for name, data in load_items_raw(version).items()}


def load_language_raw(version: str = "1.21.6") -> dict[str, str]:
    """Load raw language (translation) data for a Minecraft version.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Dictionary mapping translation keys to display strings.
    """
    return _load_json("language.json", version)


def load_protocol_raw(version: str = "1.21.6") -> dict:
    """Load raw protocol data for a Minecraft version.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Raw protocol data dictionary.
    """
    return _load_json("protocol.json", version)


def get_item(name: str, version: str = "1.21.6") -> Item:
    """Get a single item by name.

    Args:
        name: Item name (e.g., 'diamond', 'stick')
        version: Minecraft version

    Returns:
        Item object

    Raises:
        KeyError: If item name not found in version data
    """
    items = load_items(version)
    return items[name]
