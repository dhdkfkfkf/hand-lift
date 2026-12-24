package handlift;

import com.evacipated.cardcrawl.modthespire.lib.SpirePatch;
import com.evacipated.cardcrawl.modthespire.lib.SpirePostfixPatch;
import com.megacrit.cardcrawl.cards.AbstractCard;
import com.megacrit.cardcrawl.cards.CardGroup;
import com.megacrit.cardcrawl.characters.AbstractPlayer;
import com.megacrit.cardcrawl.core.Settings;
import com.megacrit.cardcrawl.dungeons.AbstractDungeon;
import com.megacrit.cardcrawl.rooms.AbstractRoom;

/**
 * 战斗内手牌重排后做一次纵向校正：
 * 1. 将最低的手牌抬到屏幕底部上方，保证卡面底边和说明完整露出；
 * 2. 若原版扇形纵向跨度超出安全区，仅压小纵向弧度，横向扇形、角度、出牌与选牌逻辑不变；
 * 3. 手牌最高点留在原版悬停位置下方，悬停时仍会正常上移并放大。
 * 已处于安全区的手牌不会重复调整，便于与其它手牌布局模组共存。
 */
@SpirePatch(clz = CardGroup.class, method = "refreshHandLayout")
public class HandLiftPatch {

    /** 512 像素卡面贴图的可见内容底边 y=469 相对中心 256 的偏移。 */
    private static final float CARD_CONTENT_BOTTOM = 213.0F;
    /** 原版 refreshHandLayout 给手牌设定的常态缩放。 */
    private static final float HAND_DRAW_SCALE = 0.75F;
    /** 卡面底边与屏幕底部保留的空隙。 */
    private static final float BOTTOM_MARGIN = 4.0F;
    /** 常态手牌最高点与原版悬停位置之间保留的空隙。 */
    private static final float HOVER_CLEARANCE = 8.0F;

    @SpirePostfixPatch
    public static void Postfix(CardGroup __instance) {
        apply(__instance);
    }

    public static void refreshCurrentHand() {
        try {
            if (AbstractDungeon.player != null && AbstractDungeon.player.hand != null) {
                AbstractDungeon.player.hand.refreshHandLayout();
            }
        } catch (Throwable ignored) {
        }
    }

    private static void apply(CardGroup group) {
        if (!HandLiftConfig.enabled() || group == null || group.group == null || group.group.isEmpty()) {
            return;
        }
        AbstractPlayer player = AbstractDungeon.player;
        if (player == null || player.hand != group) {
            return;
        }
        AbstractRoom room;
        try {
            room = AbstractDungeon.getCurrRoom();
        } catch (Throwable ignored) {
            return;
        }
        if (room == null || room.phase != AbstractRoom.RoomPhase.COMBAT) {
            return;
        }

        float scale = Settings.scale;
        float minCenterY = (CARD_CONTENT_BOTTOM * HAND_DRAW_SCALE + BOTTOM_MARGIN) * scale;
        float maxCenterY = AbstractPlayer.HOVER_CARD_Y_POSITION - HOVER_CLEARANCE * scale;
        if (maxCenterY <= minCenterY) {
            return;
        }

        float lowest = Float.MAX_VALUE;
        float highest = -Float.MAX_VALUE;
        for (AbstractCard card : group.group) {
            if (card == null) {
                continue;
            }
            if (card.target_y < lowest) {
                lowest = card.target_y;
            }
            if (card.target_y > highest) {
                highest = card.target_y;
            }
        }
        if (lowest == Float.MAX_VALUE) {
            return;
        }
        if (lowest >= minCenterY && highest <= maxCenterY) {
            return;
        }
        if (lowest >= maxCenterY) {
            return;
        }

        float targetMin = Math.max(minCenterY, lowest);
        float available = maxCenterY - targetMin;
        if (available <= 0.0F) {
            return;
        }
        float span = highest - lowest;
        float factor = span > available && span > 0.0F ? available / span : 1.0F;
        for (AbstractCard card : group.group) {
            if (card == null) {
                continue;
            }
            card.target_y = targetMin + (card.target_y - lowest) * factor;
        }
    }
}
