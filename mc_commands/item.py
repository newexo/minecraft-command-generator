"""Item data models for Minecraft command generation."""

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class Item(BaseModel):
    """Represents a Minecraft item.

    Attributes:
        id: Numeric item ID
        name: Canonical item name (e.g., 'diamond', 'oak_log')
        display_name: Human-readable item name (e.g., 'Diamond')
        stack_size: Maximum number of items in a stack (1-64)
        enchant_categories: Enchantment categories this item supports
            (e.g., ['equippable', 'armor']); absent for items that
            cannot be enchanted.
        repair_with: Item names usable in an anvil to repair this item
            (e.g., ['netherite_ingot']); absent for non-repairable items.
        max_durability: Maximum durability for tools/armor; absent for
            items without durability.
    """

    model_config = ConfigDict(populate_by_name=True)

    id: int = Field(..., description="Numeric item ID")
    name: str = Field(..., description="Canonical item name")
    display_name: str = Field(
        ..., alias="displayName", description="Human-readable item name"
    )
    stack_size: int = Field(
        ...,
        alias="stackSize",
        ge=1,
        le=64,
        description="Maximum stack size",
    )
    enchant_categories: Optional[list[str]] = Field(
        default=None,
        alias="enchantCategories",
        description="Enchantment categories this item supports",
    )
    repair_with: Optional[list[str]] = Field(
        default=None,
        alias="repairWith",
        description="Item names usable to repair this item",
    )
    max_durability: Optional[int] = Field(
        default=None,
        alias="maxDurability",
        ge=1,
        description="Maximum durability for tools/armor",
    )

    def components_str(self) -> Optional[str]:
        """Return the SNBT components fragment for this item, or None.

        Plain items have no data components and return None. Subclasses
        representing items with intrinsic component data (e.g., PotionItem)
        override this to emit the appropriate ``components:{...}`` SNBT
        fragment, ready to be inserted into a container-item or give
        command alongside ``id`` / ``count``.
        """
        return None


class PotionItem(Item):
    """A potion-typed item carrying an intrinsic ``potion_contents`` component.

    Attributes:
        potion_type: Potion identifier as it appears in
            ``potion_contents.potion`` (e.g., 'water_breathing',
            'long_water_breathing'). Rendered as
            ``minecraft:<potion_type>``.
    """

    potion_type: str = Field(..., description="Potion identifier")

    def components_str(self) -> str:
        """Render the ``potion_contents`` data component for this potion."""
        return (
            'components:{"minecraft:potion_contents":'
            f'{{potion:"minecraft:{self.potion_type}"}}}}'
        )


# Default SNBT for one bee entry inside the beehive ``bees`` component.
# ``ticks_in_hive`` / ``min_ticks_in_hive`` are stated explicitly because
# recent Minecraft Java versions appear to require them despite the docs
# implying defaults exist.
_DEFAULT_BEE_ENTRY = (
    '{entity_data:{id:"minecraft:bee"},ticks_in_hive:0,min_ticks_in_hive:600}'
)


class BeehiveItem(Item):
    """A beehive that may carry a pre-populated ``bees`` data component.

    Each bee entry is rendered with hard-coded defaults
    (``id:"minecraft:bee"``, ``ticks_in_hive:0``, ``min_ticks_in_hive:600``).

    A ``bee_count`` of 0 renders no ``bees`` component at all, making the
    resulting command identical to giving a plain beehive item.

    Attributes:
        bee_count: Number of bees in the hive (>= 0).
    """

    bee_count: int = Field(..., ge=0, description="Number of bees in the hive (>= 0)")

    def components_str(self) -> Optional[str]:
        """Render the ``bees`` data component, or None if there are no bees."""
        if self.bee_count == 0:
            return None
        entries = ",".join([_DEFAULT_BEE_ENTRY] * self.bee_count)
        return f'components:{{"minecraft:bees":[{entries}]}}'
