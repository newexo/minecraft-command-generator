"""Tests for minecraft-data loaders."""

import pytest

from mc_commands.item import BeehiveItem, Item, PotionItem
from mc_commands.loaders import (
    get_beehive,
    get_item,
    get_potion,
    load_effects_raw,
    load_items,
    load_items_raw,
    load_language_raw,
    load_potion_registry,
    load_protocol_raw,
)


class TestLoadItemsRaw:
    """Tests for load_items_raw function."""

    def test_returns_dict_keyed_by_name(self, version):
        """load_items_raw returns a dict keyed by item name."""
        raw = load_items_raw(version)
        assert isinstance(raw, dict)
        assert raw["diamond"]["name"] == "diamond"

    def test_preserves_camel_case_keys(self, version):
        """Raw entries keep original minecraft-data camelCase keys."""
        raw = load_items_raw(version)
        diamond = raw["diamond"]
        assert "displayName" in diamond
        assert "stackSize" in diamond

    def test_includes_optional_fields_when_present(self, version):
        """Items with optional metadata expose those camelCase keys."""
        chestplate = load_items_raw(version)["netherite_chestplate"]
        # Exact durability differs across versions (see the 1.21.6-pinned test
        # below for the canonical in-game value).
        assert chestplate["maxDurability"] >= 1
        assert chestplate["repairWith"] == ["netherite_ingot"]
        assert "armor" in chestplate["enchantCategories"]

    def test_omits_optional_fields_when_absent(self, version):
        """A plain block has no optional metadata keys."""
        dirt = load_items_raw(version)["dirt"]
        assert "maxDurability" not in dirt
        assert "repairWith" not in dirt
        assert "enchantCategories" not in dirt


class TestLoadLanguageRaw:
    """Tests for load_language_raw function."""

    def test_returns_flat_string_dict(self, version):
        """load_language_raw returns a flat dict of translation keys to strings."""
        lang = load_language_raw(version)
        assert isinstance(lang, dict)
        assert all(isinstance(v, str) for v in list(lang.values())[:50])

    def test_contains_potion_effect_keys(self, version):
        """Language data includes potion-of-effect translation keys."""
        lang = load_language_raw(version)
        assert (
            lang["item.minecraft.potion.effect.water_breathing"]
            == "Potion of Water Breathing"
        )
        assert (
            lang["item.minecraft.potion.effect.night_vision"]
            == "Potion of Night Vision"
        )

    def test_contains_splash_and_lingering_variants(self, version):
        """Language data includes splash and lingering potion variants."""
        lang = load_language_raw(version)
        assert (
            lang["item.minecraft.splash_potion.effect.water_breathing"]
            == "Splash Potion of Water Breathing"
        )
        assert (
            lang["item.minecraft.lingering_potion.effect.water_breathing"]
            == "Lingering Potion of Water Breathing"
        )


class TestLoadProtocolRaw:
    """Tests for load_protocol_raw function."""

    def test_returns_dict_with_top_level_sections(self, version):
        """load_protocol_raw returns a dict with expected top-level sections."""
        proto = load_protocol_raw(version)
        assert isinstance(proto, dict)
        for section in ("types", "handshaking", "play"):
            assert section in proto


class TestLoadEffectsRaw:
    """Tests for load_effects_raw function."""

    def test_returns_dict_keyed_by_name(self, version):
        """load_effects_raw returns a dict keyed by PascalCase effect name."""
        raw = load_effects_raw(version)
        assert isinstance(raw, dict)
        assert raw["WaterBreathing"]["name"] == "WaterBreathing"

    def test_entries_have_required_fields(self, version):
        """Each effect entry carries id/name/displayName/type."""
        for effect in load_effects_raw(version).values():
            assert {"id", "name", "displayName", "type"} <= set(effect.keys())

    def test_contains_known_effects(self, version):
        """Common effects (positive and negative) are present."""
        raw = load_effects_raw(version)
        for name in ("Speed", "WaterBreathing", "NightVision", "Poison", "Weakness"):
            assert name in raw

    def test_effect_types_are_good_or_bad(self, version):
        """Every effect has a 'type' of either 'good' or 'bad'."""
        for effect in load_effects_raw(version).values():
            assert effect["type"] in ("good", "bad")

    def test_effect_count_for_1_21_6(self):
        """1.21.6 ships 39 effects (pinned to catch upstream drift)."""
        assert len(load_effects_raw("1.21.6")) == 39


class TestLoadPotionRegistry:
    """Tests for load_potion_registry function."""

    def test_returns_id_to_display_name_dict(self, version):
        """Registry is a dict of potion identifier -> display name."""
        registry = load_potion_registry(version)
        assert isinstance(registry, dict)
        assert all(
            isinstance(k, str) and isinstance(v, str) for k, v in registry.items()
        )

    def test_identifiers_have_prefix_stripped(self, version):
        """Identifiers do not retain the translation-key prefix."""
        registry = load_potion_registry(version)
        for key in registry:
            assert not key.startswith("item.")
            assert "." not in key

    def test_contains_canonical_potion_ids(self, version):
        """Common potion identifiers are present."""
        registry = load_potion_registry(version)
        for ident in (
            "water_breathing",
            "night_vision",
            "fire_resistance",
            "swiftness",
        ):
            assert ident in registry

    def test_display_names_match_potion_of_pattern(self, version):
        """Effect-bearing potions have display names of the form 'Potion of X'."""
        registry = load_potion_registry(version)
        # Sanity check a few known effect potions; non-effect entries like
        # 'water' / 'mundane' / 'awkward' don't follow the pattern.
        for ident in ("water_breathing", "night_vision", "fire_resistance"):
            assert registry[ident].startswith("Potion of ")

    def test_registry_size_for_1_21_6(self):
        """1.21.6 ships 26 base potion entries (pinned to catch upstream drift)."""
        assert len(load_potion_registry("1.21.6")) == 26


class TestLoadItems:
    """Tests for load_items function."""

    def test_load_items_returns_dict(self, version):
        """load_items returns a dictionary of Item objects."""
        items = load_items(version)
        assert isinstance(items, dict)
        assert len(items) > 0

    def test_load_items_values_are_items(self, version):
        """All values in returned dict are Item objects."""
        items = load_items(version)
        for name, item in items.items():
            assert isinstance(item, Item)
            assert item.name == name

    def test_load_items_contains_common_items(self, version):
        """Loaded items include common Minecraft items."""
        items = load_items(version)
        common_items = ["diamond", "stick", "dirt", "stone"]
        for item_name in common_items:
            assert item_name in items

    def test_load_items_diamond_properties(self, version):
        """Diamond item has expected properties."""
        items = load_items(version)
        diamond = items["diamond"]
        assert diamond.name == "diamond"
        assert diamond.stack_size == 64
        assert diamond.display_name == "Diamond"

    def test_load_items_stick_properties(self, version):
        """Stick item has expected properties."""
        items = load_items(version)
        stick = items["stick"]
        assert stick.name == "stick"
        assert stick.stack_size == 64

    def test_load_items_egg_properties(self, version):
        """Egg item has expected properties."""
        items = load_items(version)
        egg = items["egg"]
        assert egg.name == "egg"
        assert egg.stack_size == 16

    def test_load_items_unsupportable_version(self):
        """load_items raises ValueError for unsupported version."""
        with pytest.raises(ValueError):
            load_items(version="0.0.0")

    def test_load_items_populates_optional_fields(self, version):
        """Items that carry durability/repair/enchant data have those fields set."""
        chestplate = load_items(version)["netherite_chestplate"]
        # Exact durability differs across versions (see the 1.21.6-pinned test
        # below for the canonical in-game value).
        assert chestplate.max_durability is not None
        assert chestplate.max_durability >= 1
        assert chestplate.repair_with == ["netherite_ingot"]
        assert "armor" in chestplate.enchant_categories

    def test_netherite_chestplate_durability_pinned_for_1_21_6(self):
        """Pin the netherite_chestplate max_durability for 1.21.6 only.

        The in-game value is 592. 1.21.6's items.json reports it correctly;
        1.20.5's reports 1 (apparent upstream data bug). This test guards
        against regressions in the 1.21.6 value without coupling to 1.20.5's
        buggy data.
        """
        chestplate = get_item("netherite_chestplate", version="1.21.6")
        assert chestplate.max_durability == 592

    def test_load_items_optional_fields_none_when_absent(self, version):
        """Items without optional metadata have None for those fields."""
        dirt = load_items(version)["dirt"]
        assert dirt.max_durability is None
        assert dirt.repair_with is None
        assert dirt.enchant_categories is None


class TestGetItem:
    """Tests for get_item function."""

    def test_get_item_returns_item(self, version):
        """get_item returns an Item object."""
        item = get_item("diamond", version=version)
        assert isinstance(item, Item)
        assert item.name == "diamond"

    def test_get_item_diamond(self, version):
        """Can retrieve diamond item."""
        diamond = get_item("diamond", version=version)
        assert diamond.name == "diamond"
        assert diamond.stack_size == 64
        assert diamond.display_name == "Diamond"

    def test_get_item_stick(self, version):
        """Can retrieve stick item."""
        stick = get_item("stick", version=version)
        assert stick.name == "stick"
        assert stick.stack_size == 64

    def test_get_item_egg(self, version):
        """Can retrieve egg item."""
        egg = get_item("egg", version=version)
        assert egg.name == "egg"
        assert egg.stack_size == 16

    def test_get_item_leather_boots(self, version):
        """Can retrieve leather_boots item (stack_size=1)."""
        boots = get_item("leather_boots", version=version)
        assert boots.name == "leather_boots"
        assert boots.stack_size == 1

    def test_get_item_nonexistent(self, version):
        """get_item raises KeyError for nonexistent item."""
        with pytest.raises(KeyError):
            get_item("nonexistent_item_xyz_123", version=version)

    def test_get_item_unsupported_version(self):
        """get_item raises ValueError for unsupported version."""
        with pytest.raises(ValueError):
            get_item("diamond", version="0.0.0")


class TestGetPotion:
    """Tests for get_potion function."""

    def test_returns_potion_item(self, version):
        """get_potion returns a PotionItem (which is also an Item)."""
        potion = get_potion("water_breathing", version=version)
        assert isinstance(potion, PotionItem)
        assert isinstance(potion, Item)

    def test_underlying_item_is_potion(self, version):
        """The returned PotionItem's base fields come from the 'potion' item."""
        base = get_item("potion", version=version)
        potion = get_potion("water_breathing", version=version)
        assert potion.name == "potion"
        assert potion.id == base.id
        assert potion.stack_size == base.stack_size

    def test_potion_type_field_populated(self, version):
        """potion_type is set to the requested identifier."""
        potion = get_potion("night_vision", version=version)
        assert potion.potion_type == "night_vision"

    def test_display_name_from_registry(self, version):
        """display_name is the localized 'Potion of X' string."""
        potion = get_potion("water_breathing", version=version)
        assert potion.display_name == "Potion of Water Breathing"

    def test_components_str_renders_correctly(self, version):
        """The resulting PotionItem renders the expected components fragment."""
        potion = get_potion("fire_resistance", version=version)
        assert potion.components_str() == (
            'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:fire_resistance"}}'
        )

    def test_unknown_potion_raises_key_error(self, version):
        """Unknown potion identifier raises KeyError."""
        with pytest.raises(KeyError):
            get_potion("not_a_real_potion", version=version)

    def test_long_variant_not_in_registry(self, version):
        """long_/strong_ variants are not in the registry and must be rejected.

        Construct PotionItem directly if such variants are needed.
        """
        with pytest.raises(KeyError):
            get_potion("long_water_breathing", version=version)

    def test_unsupported_version_raises_value_error(self):
        """Unsupported version raises ValueError (from underlying loader)."""
        with pytest.raises(ValueError):
            get_potion("water_breathing", version="0.0.0")


class TestGetBeehive:
    """Tests for get_beehive function."""

    def test_returns_beehive_item(self, version):
        """get_beehive returns a BeehiveItem (which is also an Item)."""
        hive = get_beehive(3, version=version)
        assert isinstance(hive, BeehiveItem)
        assert isinstance(hive, Item)

    def test_underlying_item_is_beehive(self, version):
        """Base fields come from the 'beehive' item."""
        base = get_item("beehive", version=version)
        hive = get_beehive(3, version=version)
        assert hive.name == "beehive"
        assert hive.id == base.id
        assert hive.display_name == base.display_name
        assert hive.stack_size == base.stack_size

    def test_bee_count_field_populated(self, version):
        """bee_count is set to the requested count."""
        hive = get_beehive(2, version=version)
        assert hive.bee_count == 2

    def test_zero_bees_renders_no_components(self, version):
        """get_beehive(0) yields a BeehiveItem whose components_str is None."""
        hive = get_beehive(0, version=version)
        assert hive.components_str() is None

    def test_components_str_renders_for_populated_hive(self, version):
        """A populated hive renders the bees component."""
        hive = get_beehive(3, version=version)
        rendered = hive.components_str()
        assert rendered is not None
        assert rendered.startswith('components:{"minecraft:bees":[')
        assert rendered.count('id:"minecraft:bee"') == 3

    def test_unsupported_version_raises_value_error(self):
        """Unsupported version raises ValueError (from underlying loader)."""
        with pytest.raises(ValueError):
            get_beehive(3, version="0.0.0")
