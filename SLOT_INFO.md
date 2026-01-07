# Minecraft Slot Index Documentation

This document explains the difference between visual GUI indices and internal storage indices.

## GUI / Menu Indices
These match the visual layout shown in many wiki images and are what the game uses for interaction.

- **Used for**: Network packets (clicking), macros, and identifying where a slot is visually on the screen.
- **Example logic**: "The top-left slot of the visible window is 0".
- **Inventory Screen**:
  - **Hotbar**: Slots 36-44.
  - **Armor**: Slots 5-8.

## Storage / NBT Indices (What this mod exports)
These are the indices used by the game to save data and by the server to manage item positions in the player's file.

- **Used for**: Commands (`/data get`, `/item replace`), Saving to Disk (`level.dat`), and NBT editors.
- **Example logic**: "The internal list of items in the player file".
- **Player Inventory**:
  - **Hotbar**: Slots 0-8 (This is why your first hotbar slot is index 0).
  - **Main Inventory**: Slots 9-35.
  - **Armor**: Slots 36-39 (Boots=36, Leggings=37, Chestplate=38, Helmet=39).

## Why is this better for your mod?
Since your goal is to "dump data" (likely to use it in commands, datapacks, or to save a kit), you almost always want the **Storage Index**. 

If you were to use the GUI index in a command like `/item replace entity @p container.36 with diamond`, it wouldn't put it in the first hotbar slot (Storage 0). Instead, it would try to put it in the Boots slot (Storage 36), which would lead to errors or unexpected behavior.
