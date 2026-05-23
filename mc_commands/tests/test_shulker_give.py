"""Tests for the shulker_give function in mc_commands.stacking."""

import pytest

from mc_commands.give import GiveCommand
from mc_commands.item import Item, PotionItem
from mc_commands.stacking import shulker_give
from mc_commands.target import NEAREST_PLAYER, SELF, Target


class TestShulkerGive:
    """Tests for shulker_give function."""

    @pytest.fixture
    def dirt(self):
        """Item with stack_size=64."""
        return Item(id=3, name="dirt", display_name="Dirt", stack_size=64)

    @pytest.fixture
    def bucket(self):
        """Item with stack_size=16."""
        return Item(id=325, name="bucket", display_name="Bucket", stack_size=16)

    @pytest.fixture
    def shulker_box(self):
        """Shulker box item."""
        return Item(
            id=454, name="shulker_box", display_name="Shulker Box", stack_size=1
        )

    def test_simple_shulker_give(self, dirt, shulker_box):
        """Create shulker box with single item."""
        cmd = shulker_give([(dirt, 64)], shulker_box, target=NEAREST_PLAYER)
        assert isinstance(cmd, GiveCommand)
        assert cmd.targets.selector == "@p"
        assert cmd.item.item.name == "shulker_box"
        assert "container=" in cmd.item.components
        assert str(cmd).startswith("/give @p shulker_box")

    def test_multiple_items_in_shulker(self, dirt, bucket, shulker_box):
        """Create shulker box with multiple different items."""
        cmd = shulker_give([(dirt, 65), (bucket, 50)], shulker_box, target=SELF)
        assert cmd.targets.selector == "@s"
        # Should have: 2 stacks of dirt (64+1) + 4 stacks of bucket (16+16+16+2) = 6 stacks total
        assert "slot:0" in cmd.item.components
        assert "slot:5" in cmd.item.components
        assert "minecraft:dirt" in cmd.item.components
        assert "minecraft:bucket" in cmd.item.components

    def test_shulker_default_target(self, dirt, shulker_box):
        """Default target is @p."""
        cmd = shulker_give([(dirt, 32)], shulker_box)
        assert cmd.targets.selector == "@p"

    def test_shulker_named_player(self, dirt, shulker_box):
        """Target can be a player name."""
        cmd = shulker_give(
            [(dirt, 32)], shulker_box, target=Target(selector="PlayerName")
        )
        assert cmd.targets.selector == "PlayerName"

    def test_shulker_with_selector_modifiers(self, dirt, shulker_box):
        """Target can include selector modifiers."""
        cmd = shulker_give(
            [(dirt, 32)], shulker_box, target=Target(selector="@a[gamemode=survival]")
        )
        assert cmd.targets.selector == "@a[gamemode=survival]"

    def test_shulker_count_always_one(self, dirt, shulker_box):
        """Shulker box count is always 1 (can't stack shulker boxes)."""
        cmd = shulker_give([(dirt, 32)], shulker_box)
        assert cmd.count.count == 1

    def test_shulker_exceeds_capacity(self, dirt, shulker_box):
        """Raises error if items exceed 27 slot capacity."""
        # 28 stacks of single items would exceed capacity
        items = [(dirt, i) for i in range(1, 29)]  # 28 items
        with pytest.raises(ValueError, match="exceed shulker box capacity"):
            shulker_give(items, shulker_box)

    def test_shulker_at_capacity(self, dirt, bucket, shulker_box):
        """Items exactly filling 27 slots is OK."""
        # 20 stacks of dirt (64*20 = 1280) + 7 stacks of bucket (16*7 = 112) = 27 stacks
        cmd = shulker_give([(dirt, 1280), (bucket, 112)], shulker_box)
        assert isinstance(cmd, GiveCommand)
        # Verify slots go from 0 to 26
        assert "slot:0" in cmd.item.components
        assert "slot:26" in cmd.item.components
        assert "slot:27" not in cmd.item.components

    def test_shulker_invalid_quantity_raises_error(self, dirt, shulker_box):
        """Invalid item quantities raise error."""
        with pytest.raises(ValueError, match="quantity must be > 0"):
            shulker_give([(dirt, 0)], shulker_box)

    def test_shulker_empty_items_list(self, shulker_box):
        """Empty items list creates empty shulker box."""
        cmd = shulker_give([], shulker_box)
        assert isinstance(cmd, GiveCommand)
        assert "container=[]" in cmd.item.components


class TestShulkerGiveWithPotions:
    """Tests for shulker_give threading PotionItem.components_str() through."""

    @pytest.fixture
    def water_breathing(self):
        """Potion of Water Breathing."""
        return PotionItem(
            id=1076,
            name="potion",
            display_name="Potion of Water Breathing",
            stack_size=1,
            potion_type="water_breathing",
        )

    @pytest.fixture
    def night_vision(self):
        """Potion of Night Vision."""
        return PotionItem(
            id=1076,
            name="potion",
            display_name="Potion of Night Vision",
            stack_size=1,
            potion_type="night_vision",
        )

    @pytest.fixture
    def dirt(self):
        return Item(id=3, name="dirt", display_name="Dirt", stack_size=64)

    @pytest.fixture
    def shulker_box(self):
        return Item(
            id=454, name="shulker_box", display_name="Shulker Box", stack_size=1
        )

    def test_single_potion_renders_components(self, water_breathing, shulker_box):
        """A single potion in a shulker carries its components fragment."""
        cmd = shulker_give([(water_breathing, 1)], shulker_box)
        rendered = cmd.item.components
        assert (
            'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:water_breathing"}}' in rendered
        )

    def test_multiple_potion_stacks_each_get_components(
        self, water_breathing, shulker_box
    ):
        """Each stack of a stack_size=1 potion gets its own components fragment."""
        cmd = shulker_give([(water_breathing, 3)], shulker_box)
        rendered = cmd.item.components
        # Three stacks → three occurrences of the components fragment.
        assert rendered.count("minecraft:potion_contents") == 3
        # Slots 0, 1, 2 occupied.
        for slot in ("slot:0", "slot:1", "slot:2"):
            assert slot in rendered

    def test_full_command_for_single_potion(self, water_breathing, shulker_box):
        """Exact SNBT output for the canonical 'one potion in a box' command."""
        cmd = shulker_give([(water_breathing, 1)], shulker_box)
        assert str(cmd) == (
            "/give @p shulker_box[container=["
            '{slot:0,item:{id:"minecraft:potion",count:1,'
            'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:water_breathing"}}}}'
            "]]"
        )

    def test_mixed_plain_and_potion_items(
        self, dirt, water_breathing, night_vision, shulker_box
    ):
        """Plain items and potions can coexist in one shulker."""
        cmd = shulker_give(
            [(dirt, 64), (water_breathing, 1), (night_vision, 1)], shulker_box
        )
        rendered = cmd.item.components
        # Plain item: dirt slot has no components key.
        assert '{slot:0,item:{id:"minecraft:dirt",count:64}}' in rendered
        # Potion slots have their respective potion_contents fragments.
        assert 'potion:"minecraft:water_breathing"' in rendered
        assert 'potion:"minecraft:night_vision"' in rendered

    def test_different_potions_get_distinct_components(
        self, water_breathing, night_vision, shulker_box
    ):
        """Two different potion types render distinct potion identifiers."""
        cmd = shulker_give([(water_breathing, 1), (night_vision, 1)], shulker_box)
        rendered = cmd.item.components
        assert rendered.count("minecraft:potion_contents") == 2
        assert 'potion:"minecraft:water_breathing"' in rendered
        assert 'potion:"minecraft:night_vision"' in rendered
