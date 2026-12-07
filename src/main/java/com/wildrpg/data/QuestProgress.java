package com.wildrpg.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;

/**
 * 오늘의 의뢰 하나의 진행 상태. HUD 트래커가 서버 데이터 없이 그릴 수 있게 제목 키와 목표 수를 같이 들고 다닙니다.
 */
public record QuestProgress(String id, String titleKey, int required, int progress, boolean claimed) {
	public static final Codec<QuestProgress> CODEC = RecordCodecBuilder.create(i -> i.group(
			Codec.STRING.fieldOf("id").forGetter(QuestProgress::id),
			Codec.STRING.fieldOf("title_key").forGetter(QuestProgress::titleKey),
			Codec.INT.fieldOf("required").forGetter(QuestProgress::required),
			Codec.INT.fieldOf("progress").forGetter(QuestProgress::progress),
			Codec.BOOL.fieldOf("claimed").forGetter(QuestProgress::claimed)
	).apply(i, QuestProgress::new));

	public boolean isDone() {
		return progress >= required;
	}

	public QuestProgress withProgress(int value) {
		return new QuestProgress(id, titleKey, required, Math.min(required, value), claimed);
	}

	public QuestProgress asClaimed() {
		return new QuestProgress(id, titleKey, required, required, true);
	}
}
