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
