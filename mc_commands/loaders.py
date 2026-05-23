"""Load Minecraft data from minecraft-data package."""

import json
import os

from minecraft_data.data import get_data_path

from mc_commands.item import BeehiveItem, Item, PotionItem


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


def load_effects_raw(version: str = "1.21.6") -> dict[str, dict]:
    """Load raw status-effect dictionaries for a Minecraft version.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Dictionary mapping effect name (PascalCase, e.g., 'WaterBreathing')
        to its raw data dictionary.
    """
    return {effect["name"]: effect for effect in _load_json("effects.json", version)}


_POTION_TRANSLATION_PREFIX = "item.minecraft.potion.effect."


def load_potion_registry(version: str = "1.21.6") -> dict[str, str]:
    """Load the registry of potion identifiers for a Minecraft version.

    Returns the set of potion identifiers usable as the value of the
    ``potion_contents.potion`` data component (e.g., ``water_breathing``
    → ``minecraft:water_breathing``), paired with their localized display
    names (e.g., ``"Potion of Water Breathing"``).

    The registry is recovered from ``language.json`` by stripping the
    ``item.minecraft.potion.effect.`` prefix from translation keys. See
    the README for caveats about deriving this data from localization.

    Args:
        version: Minecraft version (e.g., '1.21.6')

    Returns:
        Dictionary mapping potion identifier to display name.
    """
    lang = load_language_raw(version)
    return {
        key[len(_POTION_TRANSLATION_PREFIX) :]: value
        for key, value in lang.items()
        if key.startswith(_POTION_TRANSLATION_PREFIX)
    }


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


def get_potion(potion_type: str, version: str = "1.21.6") -> PotionItem:
    """Get a PotionItem for a specific potion identifier.

    The ``potion_type`` is validated against ``load_potion_registry(version)``.
    Identifiers absent from the registry (including ``long_`` / ``strong_``
    duration/amplifier variants, which the registry does not enumerate) raise
    ``KeyError``; construct ``PotionItem`` directly to bypass validation.

    Args:
        potion_type: Potion identifier as used in the ``potion_contents.potion``
            component (e.g., 'water_breathing', 'night_vision').
        version: Minecraft version (e.g., '1.21.6').

    Returns:
        PotionItem whose underlying item is ``minecraft:potion`` and whose
        display name is taken from the localized potion registry.

    Raises:
        KeyError: If ``potion_type`` is not a registered potion identifier
            for this version.
    """
    registry = load_potion_registry(version)
    if potion_type not in registry:
        raise KeyError(
            f"Unknown potion identifier {potion_type!r} for version {version}. "
            "Call load_potion_registry(version) to enumerate valid identifiers."
        )
    base = get_item("potion", version)
    return PotionItem(
        id=base.id,
        name=base.name,
        display_name=registry[potion_type],
        stack_size=base.stack_size,
        potion_type=potion_type,
    )


def get_beehive(bee_count: int, version: str = "1.21.6") -> BeehiveItem:
    """Get a BeehiveItem optionally pre-populated with bees.

    Args:
        bee_count: Number of bees to place inside the hive (>= 0). 0 renders
            no ``bees`` component at all, identical to a plain beehive.
        version: Minecraft version (e.g., '1.21.6').

    Returns:
        BeehiveItem whose underlying item is ``minecraft:beehive``.
    """
    base = get_item("beehive", version)
    return BeehiveItem(
        id=base.id,
        name=base.name,
        display_name=base.display_name,
        stack_size=base.stack_size,
        bee_count=bee_count,
    )
