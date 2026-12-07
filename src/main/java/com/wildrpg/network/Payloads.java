package com.wildrpg.network;

import com.wildrpg.WildRpgMod;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/**
 * 1단계 네트워크 패킷 (기획서 13-4).
 * 잔액·레벨·의뢰 동기화는 Data Attachment 자동 동기화가 맡으므로 별도 Sync 패킷이 없습니다.
 */
public final class Payloads {
	private Payloads() {
	}

	private static final int MAX_JSON = 1 << 20;

	// ---------- 서버 → 클라이언트 ----------

	/** 화면 열기/새로고침. screen = "shop" | "quests" | "forge", json = 화면에 그릴 데이터. */
	public record OpenScreen(String screen, String json) implements CustomPacketPayload {
		public static final Type<OpenScreen> TYPE = new Type<>(WildRpgMod.id("open_screen"));
		public static final StreamCodec<ByteBuf, OpenScreen> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, OpenScreen::screen,
				ByteBufCodecs.stringUtf8(MAX_JSON), OpenScreen::json,
				OpenScreen::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	/** 강화 결과. outcome: 0 성공, 1 유지, 2 하락, 3 보호 주문서로 하락 방지. */
	public record ForgeResult(int outcome, int newLevel) implements CustomPacketPayload {
		public static final Type<ForgeResult> TYPE = new Type<>(WildRpgMod.id("forge_result"));
		public static final StreamCodec<ByteBuf, ForgeResult> CODEC = StreamCodec.composite(
				ByteBufCodecs.VAR_INT, ForgeResult::outcome,
				ByteBufCodecs.VAR_INT, ForgeResult::newLevel,
				ForgeResult::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	// ---------- 클라이언트 → 서버 ----------

	/** 단축키로 화면 요청 (지금은 의뢰 화면만 허용). */
	public record RequestScreen(String screen) implements CustomPacketPayload {
		public static final Type<RequestScreen> TYPE = new Type<>(WildRpgMod.id("request_screen"));
		public static final StreamCodec<ByteBuf, RequestScreen> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, RequestScreen::screen,
				RequestScreen::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	public record ShopBuy(String entryId, int quantity) implements CustomPacketPayload {
		public static final Type<ShopBuy> TYPE = new Type<>(WildRpgMod.id("shop_buy"));
		public static final StreamCodec<ByteBuf, ShopBuy> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, ShopBuy::entryId,
				ByteBufCodecs.VAR_INT, ShopBuy::quantity,
				ShopBuy::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	/** 빠른 판매. all=true 면 해당 아이템을 묶음 단위로 가능한 만큼 전부 판매. */
	public record ShopSell(String itemId, boolean all) implements CustomPacketPayload {
		public static final Type<ShopSell> TYPE = new Type<>(WildRpgMod.id("shop_sell"));
		public static final StreamCodec<ByteBuf, ShopSell> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, ShopSell::itemId,
				ByteBufCodecs.BOOL, ShopSell::all,
				ShopSell::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	/** action = "claim" | "reroll" */
	public record QuestAction(String action, int slot) implements CustomPacketPayload {
		public static final Type<QuestAction> TYPE = new Type<>(WildRpgMod.id("quest_action"));
		public static final StreamCodec<ByteBuf, QuestAction> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, QuestAction::action,
				ByteBufCodecs.VAR_INT, QuestAction::slot,
				QuestAction::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	/** 2단계 화면 버튼. action = "learn_skill"(arg = 스킬 id) | "appraise". */
	public record RpgAction(String action, String arg) implements CustomPacketPayload {
		public static final Type<RpgAction> TYPE = new Type<>(WildRpgMod.id("rpg_action"));
		public static final StreamCodec<ByteBuf, RpgAction> CODEC = StreamCodec.composite(
				ByteBufCodecs.STRING_UTF8, RpgAction::action,
				ByteBufCodecs.STRING_UTF8, RpgAction::arg,
				RpgAction::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}

	/** 주 손에 든 장비를 강화. 보조 재료는 인벤토리에서 1개씩 소모. */
	public record ForgeAction(boolean useStone, boolean useLegendaryStone, boolean useProtection) implements CustomPacketPayload {
		public static final Type<ForgeAction> TYPE = new Type<>(WildRpgMod.id("forge_action"));
		public static final StreamCodec<ByteBuf, ForgeAction> CODEC = StreamCodec.composite(
				ByteBufCodecs.BOOL, ForgeAction::useStone,
				ByteBufCodecs.BOOL, ForgeAction::useLegendaryStone,
				ByteBufCodecs.BOOL, ForgeAction::useProtection,
				ForgeAction::new);

		@Override
		public Type<? extends CustomPacketPayload> type() {
			return TYPE;
		}
	}
}
