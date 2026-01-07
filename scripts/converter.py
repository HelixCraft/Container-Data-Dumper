import sys
import argparse
import snbt
from snbt import TypedValue

# Helper for NBT types
def byte(val): return TypedValue(int(val), 'b')
def short(val): return TypedValue(int(val), 's')
def long(val): return TypedValue(int(val), 'l')

def unwrap(val):
    if isinstance(val, TypedValue):
        return val.value
    return val

def convert_nbt_to_components(data):
    """
    Converts 1.20 NBT structure to 1.21.5+ Data Components.
    Can handle: 
    - Full Item: {id: "...", Count: ..., tag: {...}}
    - Container Item: {Slot: ..., id: "...", Count: ..., tag: {...}}
    - Bare Tag: {Damage: ..., Enchantments: ...}
    """
    if not isinstance(data, dict):
        return data

    res = {}
    
    # 1. Handle Item/Container metadata
    # Casing: 1.20 uses 'id', 'Count', 'Slot'
    # 1.21.5+ uses 'id', 'count', 'slot' (usually count is lowercase in stack)
    
    if 'id' in data:
        res['id'] = unwrap(data['id'])
    
    count = data.get('Count', data.get('count'))
    if count is not None:
        res['count'] = unwrap(count)
        
    slot = data.get('Slot', data.get('slot'))
    # If we are in a container context, 'slot' is top level in 1.21.5+
    # But wait, the standard item stack format doesn't have slot.
    # Slots are part of the list elements in 'container' component.
    
    # Process the 'tag' (legacy NBT)
    tag = data.get('tag', {})
    
    # If it's a bare tag (no id/Count), treat the whole 'data' as 'tag'
    if not res and not slot and any(k in data for k in ['Damage', 'Enchantments', 'display', 'BlockEntityTag']):
        tag = data

    components = {}
    
    if isinstance(tag, dict):
        # Damage
        if 'Damage' in tag:
            components['minecraft:damage'] = unwrap(tag['Damage'])
        
        # Enchantments
        if 'Enchantments' in tag:
            ench_list = tag['Enchantments']
            if isinstance(ench_list, list):
                levels = {}
                for e in ench_list:
                    if isinstance(e, dict):
                        e_id = unwrap(e.get('id'))
                        e_lvl = unwrap(e.get('lvl', 1))
                        if e_id: levels[e_id] = e_lvl
                if levels:
                    components['minecraft:enchantments'] = {'levels': levels}

        # Display
        if 'display' in tag:
            d = tag['display']
            if 'Name' in d: components['minecraft:custom_name'] = unwrap(d['Name'])
            if 'Lore' in d: 
                lore = d['Lore']
                if isinstance(lore, list):
                    components['minecraft:lore'] = [unwrap(l) for l in lore]
                else:
                    components['minecraft:lore'] = [unwrap(lore)]
            if 'color' in d: components['minecraft:dyed_color'] = unwrap(d['color'])

        # BlockEntityTag
        if 'BlockEntityTag' in tag:
            bet = tag['BlockEntityTag']
            if isinstance(bet, dict):
                if 'Items' in bet:
                    items = []
                    for it in bet['Items']:
                        # Recursively convert item
                        conv = convert_nbt_to_components(it)
                        # Container structure: {slot: ..., item: {...}}
                        item_slot = unwrap(it.get('Slot', it.get('slot', 0)))
                        items.append({'slot': item_slot, 'item': conv})
                    components['minecraft:container'] = items
                
                # Filter out already mapped/internal fields
                extra = {unwrap(k):v for k,v in bet.items() if unwrap(k) not in ['Items', 'id', 'x', 'y', 'z']}
                if extra:
                    components['minecraft:block_entity_data'] = extra

        # Unmapped tags -> custom_data
        mapped = ['Damage', 'Enchantments', 'RepairCost', 'display', 'BlockEntityTag', 'AttributeModifiers']
        custom = {unwrap(k):v for k,v in tag.items() if unwrap(k) not in mapped}
        if custom:
            components['minecraft:custom_data'] = custom

    if components:
        res['components'] = components

    # If it was a container item, we might want to return the slot wrapper
    # But usually this function is called per item.
    return res

def convert_components_to_nbt(data):
    """
    Converts 1.21.5+ Data Components to 1.20 NBT.
    """
    if not isinstance(data, dict):
        return data

    # Check for {slot: ..., item: ...} structure (Container item in 1.21.5+)
    if 'slot' in data and 'item' in data:
        slot_val = data['slot']
        item_data = data['item']
        res = convert_components_to_nbt(item_data)
        res['Slot'] = byte(slot_val)
        return res

    res = {}
    
    # id and count
    if 'id' in data:
        res['id'] = data['id']
    if 'count' in data:
        res['Count'] = byte(data['count'])
        
    tag = {}
    components = data.get('components', data if any(k.startswith('minecraft:') for k in data.keys()) else {})

    if isinstance(components, dict):
        # Damage
        if 'minecraft:damage' in components:
            tag['Damage'] = int(unwrap(components['minecraft:damage']))
        
        # Enchantments
        if 'minecraft:enchantments' in components:
            ench = components['minecraft:enchantments']
            levels = ench.get('levels', ench) if isinstance(ench, dict) else {}
            elist = []
            for eid, elvl in levels.items():
                elist.append({'id': eid, 'lvl': short(elvl)})
            if elist:
                tag['Enchantments'] = elist
        
        # Display
        display = {}
        if 'minecraft:custom_name' in components: display['Name'] = components['minecraft:custom_name']
        if 'minecraft:lore' in components: display['Lore'] = components['minecraft:lore']
        if 'minecraft:dyed_color' in components: display['color'] = components['minecraft:dyed_color']
        if display:
            tag['display'] = display
            
        # Container
        if 'minecraft:container' in components:
            items = []
            for it in components['minecraft:container']:
                # Recursively convert inner item
                conv = convert_components_to_nbt(it)
                items.append(conv)
            tag['BlockEntityTag'] = {'Items': items}
            
        # Block Entity Data
        if 'minecraft:block_entity_data' in components:
            bet = tag.get('BlockEntityTag', {})
            bet.update(components['minecraft:block_entity_data'])
            tag['BlockEntityTag'] = bet
            
        # Custom Data
        if 'minecraft:custom_data' in components:
            tag.update(components['minecraft:custom_data'])

    if tag:
        # If input was bare components, return only the tag part (or specific mapping)
        if 'id' not in data and 'count' not in data:
            # Check if we should wrap in BlockEntityTag if it only contains that
            if len(tag) == 1 and 'BlockEntityTag' in tag:
                 return tag
            return tag
        res['tag'] = tag
        
    return res

def main():
    parser = argparse.ArgumentParser(description="Convert between NBT and Data Components")
    parser.add_argument('file', help="Input file containing SNBT data")
    parser.add_argument('--reverse', action='store_true', help="Convert from Data Components to NBT")
    args = parser.parse_args()

    try:
        with open(args.file, 'r') as f:
            content = f.read()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

    parsed = snbt.parse_snbt(content)
    if parsed is None:
        print("Error: Could not parse input.")
        sys.exit(1)

    if isinstance(parsed, list):
        out = []
        for x in parsed:
            if args.reverse:
                out.append(convert_components_to_nbt(x))
            else:
                out.append(convert_nbt_to_components(x))
    else:
        if args.reverse:
            out = convert_components_to_nbt(parsed)
        else:
            out = convert_nbt_to_components(parsed)

    print(snbt.dump_snbt(out, indent=2))

if __name__ == "__main__":
    main()
