"""Container item models for Minecraft commands."""

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class ContainerItem(BaseModel):
    """A single item in a container."""

    slot: int = Field(
        ..., ge=0, le=26, description="Container slot (0-26 for shulker boxes)"
    )
    item_id: str = Field(..., description="Item ID (e.g., 'minecraft:dirt')")
    count: int = Field(1, ge=1, le=64, description="Item count (1-64)")
    components: Optional[str] = Field(
        default=None,
        description=(
            "Optional SNBT data-component fragment for this slot's item, "
            'e.g. \'components:{"minecraft:potion_contents":'
            '{potion:"minecraft:water_breathing"}}\'. Typically obtained from '
            "Item.components_str()."
        ),
    )

    @field_validator("item_id")
    @classmethod
    def validate_item_id(cls, v: str) -> str:
        """Validate item ID format."""
        v = v.strip()
        if not v or ":" not in v:
            raise ValueError(
                "Item ID must be in format 'namespace:name' (e.g., 'minecraft:dirt')"
            )
        return v

    @field_validator("components")
    @classmethod
    def validate_components(cls, v: Optional[str]) -> Optional[str]:
        """If present, the fragment must start with the ``components:`` key."""
        if v is None:
            return None
        v = v.strip()
        if not v.startswith("components:"):
            raise ValueError(
                "components must start with 'components:' "
                "(e.g., 'components:{\"minecraft:potion_contents\":{...}}')"
            )
        return v

    def to_snbt(self) -> str:
        """Render this slot as an SNBT fragment for a container component."""
        inner = f'id:"{self.item_id}",count:{self.count}'
        if self.components:
            inner += f",{self.components}"
        return f"{{slot:{self.slot},item:{{{inner}}}}}"


class Container(BaseModel):
    """Container component for holding items (shulker boxes, chests, etc.)."""

    items: list[ContainerItem] = Field(
        ..., description="List of items in the container"
    )

    def to_component(self) -> str:
        """Generate the container component string.

        Returns:
            Component string like: [container=[{slot:0,item:{id:"minecraft:dirt",count:64}}, ...]]
        """
        items_str = ",".join(item.to_snbt() for item in self.items)
        return f"[container=[{items_str}]]"
