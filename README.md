# 手牌上移（Hand Lift）

![封面](publish/cover.png)

《杀戮尖塔 1》的轻量界面 Mod：战斗内将**全部手牌整体抬高**，让每张牌的底部、说明文字与卡面边缘完整露出。

不改动任何卡牌设计，保留原版扇形布局、悬停放大、出牌与选牌操作；只依赖 BaseMod，支持所有角色与模组卡牌，不绑定任何角色 Mod。

- GitHub：https://github.com/dhdkfkfkf/hand-lift
- 创意工坊：https://steamcommunity.com/sharedfiles/filedetails/?id=3862151846

## 效果

- 原版手牌位置偏低，卡牌底部、类型标牌或说明文字容易落到屏幕外。
- 只调整竖直位置：最低手牌底部留出空隙，整张卡面完整可见。
- 若原版纵向扇形跨度超过安全区，只压小纵向弧度；横向扇形、倾斜角度与出牌逻辑不变。
- 手牌最高点始终留在原版悬停位置下方，悬停时仍会正常上移并放大。
- 已经处于安全区的手牌不会重复调整，兼容其它手牌布局 Mod；与《数学家梵高》内置的手牌上移同时启用也不会叠加抬高。

## 设置

默认开启。可在 **Mods → 手牌上移** 设置页关闭；关闭后立即恢复原版手牌位置并记住设置。

## 安装

1. 安装 ModTheSpire（3.30.0+）、BaseMod。
2. 把 `handlift.jar` 放进游戏的 `mods/` 目录。
3. 启动 ModTheSpire，勾选「手牌上移」与 BaseMod。

适配游戏版本 `12-18-2022`（Steam 版 v2.3），Java 8。

## 从源码构建

```bash
bash scripts/build.sh
# 产物：dist/handlift.jar
```

依赖：JDK 8 与本地 `desktop-1.0.jar`、`BaseMod.jar`、`ModTheSpire.jar`，可通过 `JDK_HOME` / `LIB_DIR` 覆盖路径。

## 许可证

本仓库暂未附带开源许可证。
