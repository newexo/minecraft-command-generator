"""Tests for Item model."""

import pytest
from pydantic import ValidationError

from mc_commands.item import BeehiveItem, Item, PotionItem
from mc_commands.loaders import load_items_raw


@pytest.fixture
def minecraft_items(version):
    """Raw minecraft-data items for the parametrized version fixture."""
    return load_items_raw(version)


class TestItem:
    """Tests for the Item model."""

    def test_create_item_with_snake_case_fields(self):
        """Create an item using snake_case field names."""
        item = Item(id=264, name="diamond", display_name="Diamond", stack_size=64)

        assert item.id == 264
        assert item.name == "diamond"
        assert item.display_name == "Diamond"
        assert item.stack_size == 64

    def test_create_item_with_minecraft_data_aliases(self):
        """Create an item from minecraft-data using camelCase aliases."""
        data = {
            "id": 264,
            "name": "diamond",
            "displayName": "Diamond",
            "stackSize": 64,
        }
        item = Item(**data)

        assert item.id == 264
        assert item.name == "diamond"
        assert item.display_name == "Diamond"
        assert item.stack_size == 64

    def test_stick_from_real_data(self, minecraft_items):
        """Load stick item from real minecraft-data."""
        stick_data = minecraft_items["stick"]
        item = Item(**stick_data)

        assert item.name == "stick"
        assert item.stack_size == 64
        assert item.display_name == "Stick"

    def test_egg_from_real_data(self, minecraft_items):
        """Load egg item from real minecraft-data."""
        egg_data = minecraft_items["egg"]
        item = Item(**egg_data)

        assert item.name == "egg"
        assert item.stack_size == 16
        assert item.display_name == "Egg"

    def test_leather_boots_from_real_data(self, minecraft_items):
        """Load leather boots from real minecraft-data."""
        boots_data = minecraft_items["leather_boots"]
        item = Item(**boots_data)

        assert item.name == "leather_boots"
        assert item.stack_size == 1
        assert item.display_name == "Leather Boots"

    def test_stack_size_below_min(self):
        """Stack size of 0 raises ValidationError."""
        with pytest.raises(ValidationError):
            Item(id=1, name="test", display_name="Test", stack_size=0)

    def test_stack_size_above_max(self):
        """Stack size of 65 raises ValidationError."""
        with pytest.raises(ValidationError):
            Item(id=1, name="test", display_name="Test", stack_size=65)

    def test_missing_required_field(self):
        """Missing required field raises ValidationError."""
        with pytest.raises(ValidationError):
            Item(id=1, name="test", display_name="Test")

    def test_optional_fields_default_to_none(self):
        """Optional fields default to None when not provided."""
        item = Item(id=1, name="test", display_name="Test", stack_size=64)

        assert item.enchant_categories is None
        assert item.repair_with is None
        assert item.max_durability is None

    def test_optional_fields_with_snake_case(self):
        """Optional fields accept snake_case names."""
        item = Item(
            id=1,
            name="test",
            display_name="Test",
            stack_size=1,
            enchant_categories=["armor", "durability"],
            repair_with=["iron_ingot"],
            max_durability=250,
        )

        assert item.enchant_categories == ["armor", "durability"]
        assert item.repair_with == ["iron_ingot"]
        assert item.max_durability == 250

    def test_optional_fields_with_camel_case_aliases(self):
        """Optional fields populate from minecraft-data camelCase keys."""
        data = {
            "id": 934,
            "name": "netherite_chestplate",
            "displayName": "Netherite Chestplate",
            "stackSize": 1,
            "enchantCategories": ["equippable", "armor", "durability", "vanishing"],
            "repairWith": ["netherite_ingot"],
            "maxDurability": 592,
        }
        item = Item(**data)

        assert item.enchant_categories == [
            "equippable",
            "armor",
            "durability",
            "vanishing",
        ]
        assert item.repair_with == ["netherite_ingot"]
        assert item.max_durability == 592

    def test_max_durability_below_min(self):
        """max_durability of 0 raises ValidationError."""
        with pytest.raises(ValidationError):
            Item(
                id=1,
                name="test",
                display_name="Test",
                stack_size=1,
                max_durability=0,
            )

    def test_netherite_chestplate_from_real_data(self, minecraft_items):
        """Netherite chestplate carries enchant/repair/durability metadata."""
        item = Item(**minecraft_items["netherite_chestplate"])

        assert item.name == "netherite_chestplate"
        assert item.stack_size == 1
        # Exact durability differs across versions (see test_loaders for the
        # 1.21.6-specific pinned value).
        assert item.max_durability is not None and item.max_durability >= 1
        assert item.repair_with == ["netherite_ingot"]
        assert "armor" in item.enchant_categories

    def test_plain_item_has_no_optional_metadata(self, minecraft_items):
        """A plain block (dirt) has no enchant/repair/durability fields."""
        item = Item(**minecraft_items["dirt"])

        assert item.enchant_categories is None
        assert item.repair_with is None
        assert item.max_durability is None

    def test_plain_item_has_no_components(self):
        """Plain Item.components_str() returns None."""
        item = Item(id=1, name="test", display_name="Test", stack_size=64)
        assert item.components_str() is None


class TestPotionItem:
    """Tests for the PotionItem subclass."""

    def _make(self, potion_type: str = "water_breathing") -> PotionItem:
        return PotionItem(
            id=1076,
            name="potion",
            display_name="Potion of Water Breathing",
            stack_size=1,
            potion_type=potion_type,
        )

    def test_construct_with_potion_type(self):
        """PotionItem stores the potion_type field."""
        potion = self._make("water_breathing")
        assert potion.potion_type == "water_breathing"
        assert potion.name == "potion"
        assert potion.stack_size == 1

    def test_potion_type_required(self):
        """Missing potion_type raises ValidationError."""
        with pytest.raises(ValidationError):
            PotionItem(id=1076, name="potion", display_name="Potion", stack_size=1)

    def test_is_an_item(self):
        """PotionItem is a subclass of Item."""
        assert isinstance(self._make(), Item)

    def test_components_str_renders_potion_contents(self):
        """components_str emits the SNBT fragment for potion_contents."""
        potion = self._make("water_breathing")
        assert potion.components_str() == (
            'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:water_breathing"}}'
        )

    def test_components_str_passes_through_potion_type(self):
        """Identifier is interpolated verbatim (e.g., long_/strong_ variants)."""
        potion = self._make("long_water_breathing")
        assert potion.components_str() == (
            'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:long_water_breathing"}}'
        )


class TestBeehiveItem:
    """Tests for the BeehiveItem subclass."""

    def _make(self, bee_count: int) -> BeehiveItem:
        return BeehiveItem(
            id=472,
            name="beehive",
            display_name="Beehive",
            stack_size=64,
            bee_count=bee_count,
        )

    def test_construct_with_bee_count(self):
        """BeehiveItem stores the bee_count field."""
        hive = self._make(3)
        assert hive.bee_count == 3
        assert hive.name == "beehive"

    def test_bee_count_required(self):
        """Missing bee_count raises ValidationError."""
        with pytest.raises(ValidationError):
            BeehiveItem(id=472, name="beehive", display_name="Beehive", stack_size=64)

    def test_bee_count_negative_invalid(self):
        """bee_count below 0 raises ValidationError."""
        with pytest.raises(ValidationError):
            self._make(-1)

    def test_is_an_item(self):
        """BeehiveItem is a subclass of Item."""
        assert isinstance(self._make(0), Item)

    def test_zero_bees_renders_no_components(self):
        """bee_count == 0 yields no components string (plain beehive)."""
        hive = self._make(0)
        assert hive.components_str() is None

    def test_single_bee_renders_one_entry(self):
        """A single bee renders one entry with the default fields."""
        hive = self._make(1)
        assert hive.components_str() == (
            'components:{"minecraft:bees":['
            '{entity_data:{id:"minecraft:bee"},'
            "ticks_in_hive:0,min_ticks_in_hive:600}"
            "]}"
        )

    def test_three_bees_renders_three_entries(self):
        """Three bees render three comma-separated entries."""
        hive = self._make(3)
        rendered = hive.components_str()
        # The default-bee entry appears three times, comma-separated.
        bee_entry = (
            '{entity_data:{id:"minecraft:bee"},ticks_in_hive:0,min_ticks_in_hive:600}'
        )
        assert rendered == (
            f'components:{{"minecraft:bees":[{bee_entry},{bee_entry},{bee_entry}]}}'
        )
