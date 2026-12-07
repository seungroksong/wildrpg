package com.wildrpg.util;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Prediction;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

public final class InventoryUtil {
	private InventoryUtil() {
	}

	public static Item item(String id) {
		if (id == null || id.isEmpty()) {
			return Items.AIR;
		}
		Identifier identifier = Identifier.tryParse(id);
		return identifier == null ? Items.AIR : BuiltInRegistries.ITEM.getValue(identifier);
	}

	public static String id(Item item) {
		return BuiltInRegistries.ITEM.getKey(item).toString();
	}

	/** 인벤토리에 넣고, 자리가 없으면 발밑에 떨어뜨립니다. */
	public static void give(ServerPlayer player, ItemStack stack) {
		if (stack.isEmpty()) {
			return;
		}
		ItemStack copy = stack.copy();
		if (!player.getInventory().add(copy) && !copy.isEmpty()) {
			player.drop(copy, false, Prediction.SERVER_ONLY);
		}
	}

	public static void give(ServerPlayer player, Item item, int count) {
		int left = count;
		int max = Math.max(1, item.getDefaultMaxStackSize());
		while (left > 0) {
			int n = Math.min(left, max);
			give(player, new ItemStack(item, n));
			left -= n;
		}
	}

	public static int count(ServerPlayer player, Item item) {
		Inventory inv = player.getInventory();
		int total = 0;
		for (int i = 0; i < inv.getContainerSize(); i++) {
			ItemStack s = inv.getItem(i);
			if (s.is(item)) {
				total += s.getCount();
			}
		}
		return total;
	}

	/** 개수가 모자라면 아무것도 빼지 않고 false. */
	public static boolean remove(ServerPlayer player, Item item, int amount) {
		if (count(player, item) < amount) {
			return false;
		}
		Inventory inv = player.getInventory();
		int left = amount;
		for (int i = 0; i < inv.getContainerSize() && left > 0; i++) {
			ItemStack s = inv.getItem(i);
			if (s.is(item)) {
				int n = Math.min(left, s.getCount());
				s.shrink(n);
				left -= n;
			}
		}
		inv.setChanged();
		return true;
	}
}
