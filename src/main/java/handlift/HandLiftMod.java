package handlift;

import basemod.BaseMod;
import basemod.ModLabeledToggleButton;
import basemod.ModPanel;
import basemod.interfaces.PostInitializeSubscriber;
import com.badlogic.gdx.graphics.Color;
import com.evacipated.cardcrawl.modthespire.lib.SpireInitializer;
import com.megacrit.cardcrawl.core.Settings;
import com.megacrit.cardcrawl.helpers.FontHelper;
import com.megacrit.cardcrawl.helpers.ImageMaster;

/**
 * 手牌上移：战斗内抬高全部手牌，使每张牌的底部与说明完整露出。
 *
 * <p>只依赖 BaseMod；不修改任何卡牌数据或卡面资源。
 */
@SpireInitializer
public class HandLiftMod implements PostInitializeSubscriber {

    public static final String MOD_ID = "handlift";

    public static void initialize() {
        new HandLiftMod();
    }

    public HandLiftMod() {
        HandLiftConfig.load();
        BaseMod.subscribe(this);
    }

    @Override
    public void receivePostInitialize() {
        ModPanel panel = new ModPanel();
        String label = Settings.language == Settings.GameLanguage.ZHS
                ? "启用手牌上移（战斗内抬高全部手牌，使卡牌底部完整露出）"
                : "Enable Hand Lift (raise all hand cards in combat so card bottoms are fully visible)";
        ModLabeledToggleButton toggle = new ModLabeledToggleButton(
                label, 400.0F, 700.0F, Color.WHITE, FontHelper.charDescFont,
                HandLiftConfig.enabled(), panel,
                text -> { },
                button -> {
                    HandLiftConfig.setEnabled(button.enabled);
                    HandLiftPatch.refreshCurrentHand();
                });
        panel.addUIElement(toggle);
        BaseMod.registerModBadge(
                ImageMaster.loadImage("handlift/images/ui/badge.png"),
                Settings.language == Settings.GameLanguage.ZHS ? "手牌上移" : "Hand Lift",
                "dhdkfkfkf",
                Settings.language == Settings.GameLanguage.ZHS
                        ? "战斗内抬高全部手牌，让卡牌底部与说明完整露出；保留原版扇形布局、悬停与操作逻辑。"
                        : "Raise all hand cards in combat so card bottoms and descriptions stay visible, while keeping the vanilla fan layout and interaction.",
                panel);
    }
}
