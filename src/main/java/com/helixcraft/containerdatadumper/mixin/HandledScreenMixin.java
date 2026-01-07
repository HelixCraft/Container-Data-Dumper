package com.helixcraft.containerdatadumper.mixin;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.mojang.serialization.JsonOps;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.RegistryOps;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(AbstractContainerScreen.class)
public abstract class HandledScreenMixin<T extends AbstractContainerMenu> extends Screen {

    @Shadow
    protected T menu;
    @Shadow
    protected int leftPos;
    @Shadow
    protected int topPos;
    @Shadow
    protected int imageWidth;

    protected HandledScreenMixin(Component title) {
        super(title);
    }

    @Inject(method = "init", at = @At("TAIL"))
    private void addCopyButton(CallbackInfo ci) {
        // Position the button to the right of the container GUI
        int buttonX = this.leftPos + this.imageWidth + 4;
        int buttonY = this.topPos;

        boolean isInventory = this.menu instanceof InventoryMenu
                || (Object) this instanceof CreativeModeInventoryScreen;
        String buttonText = isInventory ? "Copy Inv Data" : "Copy Container Data";

        this.addRenderableWidget(Button.builder(Component.literal(buttonText), button -> copyInventoryData(isInventory))
                .bounds(buttonX, buttonY, 130, 20)
                .build());
    }

    private void copyInventoryData(boolean isInventoryScreen) {
        if (this.minecraft == null || this.minecraft.level == null || this.minecraft.player == null)
            return;

        var registryAccess = this.minecraft.level.registryAccess();
        var ops = RegistryOps.create(JsonOps.INSTANCE, registryAccess);
        var playerInventory = this.minecraft.player.getInventory();

        JsonArray inventoryArray = new JsonArray();

        for (Slot slot : this.menu.slots) {
            if (slot.hasItem()) {
                // Filter logic
                // In Creative Mode, the "container" on the slot might be different or weird.
                // But generally, if we identify as Inventory Screen, we want items that look
                // like player inventory.
                // However, logic 'isPlayerSlot = slot.container == playerInventory' is rigid.
                // In Creative GUI, slots in the survival tab (Main tab) DO point to
                // playerInventory.
                // Other tabs don't.

                // Refined Logic:
                boolean isPlayerSlot = slot.container == playerInventory;

                if (isInventoryScreen) {
                    // Creative Mode Inventory Screen has slots for the "Palette" which are NOT
                    // player inventory.
                    // We only want to export the player's actual inventory items if they are
                    // present.
                    // BUT: In Creative Mode, you might want to copy the "Hotbar" or "Armor" which
                    // are properly linked.
                    // If we blindly skipping 'isPlayerSlot' check for creative, we might copy
                    // palette items? No.

                    if (!isPlayerSlot)
                        continue;
                } else {
                    if (isPlayerSlot)
                        continue;
                }

                ItemStack stack = slot.getItem();

                // Encode the item using the standard ItemStack Codec
                var encodedItem = ItemStack.CODEC.encodeStart(ops, stack).result();

                if (encodedItem.isPresent()) {
                    JsonObject slotEntry = new JsonObject();
                    slotEntry.addProperty("slot", slot.getContainerSlot());
                    slotEntry.add("item", encodedItem.get());
                    inventoryArray.add(slotEntry);
                }
            }
        }

        Gson gson = new GsonBuilder().setPrettyPrinting().create();
        String jsonString = gson.toJson(inventoryArray);

        this.minecraft.keyboardHandler.setClipboard(jsonString);
    }
}
