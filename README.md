# Minecraft Command Generator

Utilities for generating Minecraft Java Edition `/give` and related commands. Game data is sourced from the [PrismarineJS minecraft-data](https://github.com/PrismarineJS/minecraft-data) registry via the [python-minecraft-data](https://github.com/newexo/python-minecraft-data) wrapper.

## Data sources and caveats

### Potion registry derived from localization

`mc_commands.loaders.load_potion_registry(version)` returns the registry of potion identifiers usable as the value of the `potion_contents.potion` data component (e.g., `water_breathing` → `minecraft:water_breathing`), paired with their display names. These identifiers are recovered from `language.json` by scanning translation keys with the prefix `item.minecraft.potion.effect.`.

**Why this is fragile.** Upstream minecraft-data does not ship a dedicated potions registry. The closest dedicated file, `effects.json`, lists the 39 status effects but uses different identifiers (e.g., `Speed` rather than `swiftness`, `JumpBoost` rather than `leaping`, `InstantHealth` rather than `healing`) and includes effects with no craftable potion. The canonical mapping from in-game potion type to its `potion_contents` identifier therefore only appears in localization data.

**What is missing.** The `long_` / `strong_` duration/amplifier variants (e.g., `minecraft:long_water_breathing`) are not enumerated as translation keys; they are valid `potion_contents.potion` values in-game but do not appear in `language.json`.

**Future examination.** Re-evaluate `load_potion_registry` if:

- We need long/strong variants or effect metadata (color, base duration, particle, etc.) that language data does not carry.
- Upstream minecraft-data introduces a proper potions registry.
- We start supporting versions whose language file uses a different key convention.

In any of those cases, the loader may need to be reimplemented against a different data source — most likely a combination of `effects.json`, a hand-maintained potion→effect map in this repo, and/or a community-curated dataset outside minecraft-data.
