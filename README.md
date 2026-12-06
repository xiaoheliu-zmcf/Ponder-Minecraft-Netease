# 思索 Create Ponder（网易我的世界 ModSDK 版）

<p align="center">
  <img src="img/img.png" alt="思索场景演示：创造马达" width="760">
</p>

<p align="center">
  <b>把 Java 版 Create 的「思索（Ponder）」教学系统，带到中国版（网易）我的世界基岩 Addon 中</b><br>
  悬停物品 → 按住 <kbd>W</kbd> → 观看一段可交互的 3D 结构教学动画
</p>

---

## 这是什么？

「思索」是一套内嵌于游戏中的 **结构教学 / 演示系统**，灵感来自 Java 版 [Create 模组](https://github.com/Creators-of-Create/Create) 的 Ponder。

它允许 Addon 开发者为任意物品 / 方块注册一段「思索场景」：一个精心摆放的 3D 场景模型、一段循环播放的结构动画，以及配合动画节奏逐句出现的字幕。玩家在生存和探索的过程中，随时可以对看不懂的机器「按住 W 问一下它」，而不需要退出游戏翻 wiki。

本仓库是该功能的独立开源版本，也是 [机械动力-追梦次方（Create 基岩版移植）](https://github.com/xxx) 所使用的 Ponder 系统核心。

## 演示

玩家在容器界面中悬停一个已注册的物品（如创造马达），物品提示中会出现提示语与蓄力条：

> 按住 [W] 开始思索

蓄满后自动打开思索场景界面：

- 画面中央是 **可旋转的 3D 场景**（鼠标滚轮旋转），由循环动画驱动（如马达运转、轴传动）
- 底部字幕随进度逐句展示教学文本
- 底部控制条支持：暂停 / 重播 / 快进 / 慢速播放 / 进度条拖动 / 关闭
- `Esc` 随时退出

## 特性一览

| 特性 | 说明 |
| --- | --- |
| 🎬 3D 场景渲染 | 基于网易 `neteasePaperDoll` 纸娃娃控件渲染自定义实体（几何模型 + 贴图 + 循环动画），不占用世界内实体 |
| 🖱 鼠标滚轮旋转 | 场景支持自由旋转观察，旋转轴与初始角度均可按场景配置 |
| ⌨ 按住 W 触发 | 悬停物品后按住 W 蓄力开启，带视觉蓄力条；仅键盘模式生效，不影响手机端 |
| 🧩 数据驱动注册 | 一个 Python 字典即可注册一个场景，标题 / 字幕 / 缩放 / 旋转 / 渲染深度全部可配 |
| 🎚 播放控制 | 暂停、重播、快进、慢速、可拖动进度条，一应俱全 |
| 🪶 轻量无侵入 | 服务端几乎零逻辑（28 行），全部功能在客户端完成；作为独立 BP + RP 可直接并入任何 Addon |

## 工作原理

```
容器界面悬停物品
   │  gui.add_button_handler 监听槽位悬停，读取 item_renderer 数据
   ▼
按住 W（OnKeyPressInGame）＋ 命中已注册物品
   │  蓄力条逐帧填充（tooltip 字符串渲染）
   ▼
PopTopUI + PushScreen 打开思索界面
   │
   ▼
PonderUI（ScreenNode）
   ├── neteasePaperDoll.RenderEntity → 渲染思索实体（场景几何 + 循环动画）
   ├── OnScriptTickClient → 推进进度、驱动字幕与进度条
   └── MouseWheelClientEvent → 滚轮旋转场景
```

- 场景动画本身由实体 JSON 的循环动画驱动（如 `creative_motor.ponder_scene_0`），Python 端只负责播放进度与交互，避免每帧重置纸娃娃导致角度丢失。
- 物品悬停检测通过网易 `gui` 模块绑定原版容器的槽位按钮与 `#hover_text_suffix` / `#tooltip_text_suffix` 字符串绑定实现。

## 目录结构

```
├── Create_Ponder_BP/               # 行为包
│   ├── manifest.json
│   ├── entities/
│   └── ZmcfCreatePonderScripts/    # 脚本包（Python）
│       ├── modMain.py              # Mod 入口，注册客户端/服务端 System
│       ├── modCommon/
│       │   ├── modConfig.py        # 常量配置（按键码、UI 名、思索实体 ID）
│       │   └── PonderScenes.py     # ★ 场景注册表 —— 在这里添加你的场景
│       ├── modClient/
│       │   ├── CreatePonderClientSystem.py   # 按键、蓄力、打开界面
│       │   └── uiScripts/
│       │       ├── PonderUI.py     # 思索界面（播放控制 / 纸娃娃渲染）
│       │       └── uiProxy.py      # 原版容器悬停监听 + 蓄力提示渲染
│       └── modServer/
│           └── CreatePonderServerSystem.py
├── Create_Ponder_RP/               # 资源包
│   ├── ui/ponder_scene.json        # 思索界面 JSON UI
│   ├── entity/ponder.entity.json   # 思索实体定义
│   ├── animations/                 # 场景循环动画
│   ├── models/entity/              # 场景几何模型（Blockbench 导出）
│   └── textures/XIAOHELIU/CreatePonder/   # UI 贴图与场景贴图
└── img/
    └── img.png                     # 演示截图
```

## 安装

- 前置：网易我的世界开发平台（MC Studio）导出的中国版客户端，引擎版本 ≥ 1.18
- 将 `Create_Ponder_BP` 放入行为包目录、`Create_Ponder_RP` 放入资源包目录，并在世界中同时勾选启用
- 或者在 MC Studio 中作为 Addon 工程打开，把两个包并入你自己的 Addon

> 本功能包命名空间为 `xh_create`。并入自己的 Addon 时，请自行修改 `ZmcfStudioAddon.json`、两个 `manifest.json` 的 UUID 与命名空间，避免冲突。

## 快速上手：注册一个思索场景

编辑 `ZmcfCreatePonderScripts/modCommon/PonderScenes.py`，向 `SCENES` 字典添加一项即可：

```python
SCENES = {
    # 键：物品 ID（支持带 aux 值的完整 ID，会自动向前匹配到不带 aux 的键）
    'xh_create:creative_motor': {
        'id': 'creative_motor',          # 场景 ID，对应 RP 里的实体几何 / 动画 / 贴图命名
        'title': '创造马达',              # 界面左上角标题
        'scene': 0,                      # 场景编号（预留多场景切换）
        'lines': [                       # 字幕，按播放进度逐句出现
            '创造马达是机械动力的起点。',
            '它可以在没有燃料的情况下持续提供转速。',
            '用传动轴把它连接到别的机械上。',
        ],
        'scale': 0.42,                   # 场景缩放
        'rot_x': -30.0,                  # 初始旋转角
        'rot_y': -35.0,
        'rot_z': 0.0,
        'rotation_axis': (1, 1, 1),      # 允许滚轮旋转的轴（0=X, 1=Y, 2=Z）
        'render_depth': -100,            # 渲染深度
    },
}
```

然后为该场景准备 RP 资源（以 `creative_motor`、场景 0 为例）：

- `models/entity/<id>.ponder_scene_<n>.geo.json` —— 场景几何模型
- `animations/<id>.ponder_scene_<n>.animation.json` —— 命名为 `work` 的循环动画
- `textures/.../scene/<id>_ponder_scene_<n>.png` —— 场景贴图
- 在 `entity/ponder.entity.json` 中把实体指向你的几何 / 动画 / 贴图

模型建议用 Blockbench 搭建：把要演示的机器按真实摆放方式拼在一个虚拟平台上，存为静置帧 + 动画帧即可。

## 环境要求

| 项目 | 要求 |
| --- | --- |
| 平台 | 我的世界中国版（网易）基岩端 |
| 引擎版本 | ≥ 1.18.0 |
| ModSDK | 使用网易 ModSDK Python API（`mod.client.extraClientApi` / `mod.server.extraServerApi` / `gui`） |
| 交互模式 | 桌面键鼠模式（按住 W 触发） |

## 已知限制

- 蓄力提示依赖原版容器界面的控件路径，若你的界面深度自定义了槽位结构，可能需要调整 `uiProxy.py` 中的路径。
- 目前一个物品注册一个场景，多场景翻页为预留字段（`scene`），尚未开放切换。
- 手柄 / 触摸模式暂未接入触发方式。

## 参与

Issue / PR 欢迎用于修复与适配（例如多场景切换、手柄支持、更多播放控制）。如果这个项目帮到了你做的中国版 Addon，也欢迎告诉我。

## 授权

本项目基于 [MIT License](LICENSE) 开源。你可以自由地在自己的（中国版）Addon 中使用、修改与分发本代码，请保留原始版权声明。

## 致谢

- [Creators of Create](https://github.com/Creators-of-Create/Create) —— Ponder 系统的设计与灵感来源
- 网易 ModSDK —— 提供纸娃娃渲染与 JSON UI 扩展能力
- **追梦次方-Studio** —— 本移植版本的实现

<p align="center">
  <i>「既然看不懂说明书，那就让机器自己演示一遍。」</i>
</p>
