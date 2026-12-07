package com.wildrpg.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** 가진 탈것·펫·꾸미기 id 와, 칸(tab)마다 착용 중인 id. 펫은 "pet" 칸. */
public record CollectionData(List<String> owned, Map<String, String> equipped) {
	public static final CollectionData EMPTY = new CollectionData(List.of(), Map.of());

	public static final Codec<CollectionData> CODEC = RecordCodecBuilder.create(i -> i.group(
			Codec.STRING.listOf().fieldOf("owned").forGetter(CollectionData::owned),
			Codec.unboundedMap(Codec.STRING, Codec.STRING).fieldOf("equipped").forGetter(CollectionData::equipped)
	).apply(i, CollectionData::new));

	public boolean owns(String id) {
		return owned.contains(id);
	}

	public String equipped(String tab) {
		return equipped.get(tab);
	}

	public CollectionData withOwned(String id) {
		if (owns(id)) {
			return this;
		}
		List<String> next = new ArrayList<>(owned);
		next.add(id);
		return new CollectionData(List.copyOf(next), equipped);
	}

	public CollectionData withEquipped(String tab, String id) {
		Map<String, String> next = new HashMap<>(equipped);
		if (id == null) {
			next.remove(tab);
		} else {
			next.put(tab, id);
		}
		return new CollectionData(owned, Map.copyOf(next));
	}
}
