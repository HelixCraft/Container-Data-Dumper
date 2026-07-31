# Container Data Dumper
![Environment](https://img.shields.io/badge/Environment-Client-purple)
[![Java 21](https://img.shields.io/badge/Language-Java%2021-orange)](https://www.oracle.com/java/technologies/downloads/#java21)
[![Modrinth](https://img.shields.io/badge/Modrinth-Packet--Logger-00AF5C?logo=modrinth)](https://modrinth.com/mod/Container-Data-Dumper)
<p align="left">
  <a href="https://modrinth.com/mod/Container-Data-Dumper">
    <img src="https://github.com/user-attachments/assets/6bc92930-84f9-4eb1-ae1d-8f79775b87c6" width="200" alt="Download on Modrinth">
  </a>
</p>

## Concept
This mod allows you to easily copy the contents of containers (like Chests, Barrels, Shulker Boxes, etc.) in the form of **Data Components** (SNBT) directly to your clipboard. It adds a convenient "Copy" button to the container UI, making it perfect for developers, technical players, or anyone who needs to extract inventory data.

The mod works with **any block or entity that has a container inventory** - including Chests, Barrels, Shulker Boxes, Hoppers, Furnaces, Brewing Stands, Chest Boats, Hopper Minecarts, and more.

## Version Compatibility & Data Format
**Supported Versions:** Minecraft 1.20 - 1.21.11

### ⚠️ Important Note on Data Format
This mod **always** outputs item data using the **Data Components** format (introduced in Minecraft 1.20.5).

*   If you are playing on Minecraft **1.21+**, this is the standard format.
*   If you are playing on Minecraft **1.20 - 1.20.4** (in which NBT is the standard format), the mod will **still output Data Component format** (it does NOT convert from the older NBT structure - it directly generates the modern format).

This ensures that the output is consistent and future-proof, regardless of which version you are currently using to capture the data.

**Note on Slot Indices:** This mod uses **Storage/NBT indices** (not GUI indices) for slot numbers. This is the correct format for use in commands, datapacks, and NBT data. For more information about the difference between GUI and Storage indices, see the <a href="https://github.com/HelixCraft/Container-Data-Dumper/blob/master/SLOT_INFO.md" target="_blank">Slot Index Documentation</a>.

### Output Example
Here is an example of what the copied data looks like (Data Components format):
```json
[
  {
    "slot": 0,
    "item": {
      "id": "minecraft:netherite_sword",
      "count": 1,
      "components": {
        "minecraft:enchantments": {
          "minecraft:unbreaking": 3
        }
      }
    }
  },
  {
    "slot": 1,
    "item": {
      "id": "minecraft:netherite_chestplate",
      "count": 1,
      "components": {
        "minecraft:enchantments": {
          "minecraft:unbreaking": 3
        }
      }
    }
  },
  {
    "slot": 26,
    "item": {
      "id": "minecraft:jungle_log",
      "count": 1
    }
  }
]
```

## Usage Tip for 1.20.5+
**IMPORTANT:** Due to chat character limitations, the data copied by this mod is often too long to be pasted directly into the chat window when used in commands.

**You typically MUST use a Command Block to execute commands with this data.**

### Usage Example
To give yourself a chest containing the dumped data, use the following syntax in a command block:
```mcfunction
/give @a chest[container=<PASTE_YOUR_COPIED_DATA_HERE>]
```

### This images may also help:

<img width="231" height="218" alt="grafik" src="https://github.com/user-attachments/assets/acdc8ef7-07f3-485b-ae5b-9d229841340d" />
<br>
<br>
<br>
<img width="633" height="153" alt="grafik" src="https://github.com/user-attachments/assets/bf9147d0-c267-41ce-9071-6085b83b122b" />

> This converts to:

```json
[
  {
    "slot": 0,
    "item": {
      "id": "minecraft:netherite_sword",
      "count": 1,
      "components": {
        "minecraft:enchantments": {
          "minecraft:unbreaking": 3
        }
      }
    }
  },
  {
    "slot": 1,
    "item": {
      "id": "minecraft:netherite_chestplate",
      "count": 1,
      "components": {
        "minecraft:enchantments": {
          "minecraft:unbreaking": 3
        }
      }
    }
  },
  {
    "slot": 26,
    "item": {
      "id": "minecraft:jungle_log",
      "count": 64
    }
  }
]
```

## License

This project is licensed under the [GNU General Public License v3.0](LICENSE).
