# 小咕嘎 (Xiaoguga) — Antigravity 对话陪伴主题插件

保持 Antigravity 原生默认配色（Default Light / Default Dark）与界面布局不变，只在对话输入框右上沿贴边放置一只 Retina 高清毛绒企鹅 **小咕嘎**，并通过生命周期 Hook 随对话和任务状态自动切换动作陪伴你。

## 效果特点

- **零改色、低干扰**：不覆盖系统配色、代码高亮或首页壁纸，只挂载对话区右下角挂件。
- **Retina 高清素材**：单动作状态内嵌 `360×360` 高清透明图，待机循环内嵌 4 个 `256×256` 高清姿态。
- **贴边自适应**：锚定在 `chatColumn` 右下角输入框顶边，调整窗口宽度或侧边栏时自动跟随不变形。
- **动作自动联动**（由 `hooks.json` + `scripts/set-pose.sh` 驱动）：

| 触发场景 | 小咕嘎动作 |
| :--- | :--- |
| 新建对话 (`SessionStart`) | 打招呼挥手 (`wave`) |
| 发送道谢/夸奖消息 | 比心 + 飘小爱心 (`heart`) |
| 读文件 / 搜索 / 提问查资料 | 捧书学习 (`read`) |
| 写代码 / 改文件 / 执行命令 | 敲电脑 + 专注闪光 (`code`) |
| 启动子任务 / 浏览器 / 构建测试 | 背着红书包狂奔 (`run`) |
| 命令报错或取消 | 乖巧鞠躬 (`bow`) |
| 回复完成待机 (`Stop`) | 兴奋欢呼 → 喝茶冒热气 → 打招呼 → 比心循环 (`idle`) |

> 说明：受客户端渲染层安全限制，挂件响应的是对话与工具生命周期事件，无法响应未回车前的实时键盘输入或鼠标点击。

## 快速安装（任意主机一键同步）

### macOS / Linux

```bash
mkdir -p ~/.gemini/config/plugins
git clone https://github.com/Venustar-ZL/xiaoguga-theme.git ~/.gemini/config/plugins/xiaoguga-theme
```

安装完成后：
1. 在 Antigravity 中打开 **Settings > Appearance > Preset**，选择 **`小咕嘎`**（浅色/深色均支持）。
2. 如桌面端插件缓存未即时刷新，刷新界面或重启一次客户端即可看到预设并激活 `hooks.json`。

### 更新到最新版本

由于运行期间 Hook 会动态切换 `themes/` 指向的状态文件，拉取更新前先复位 `themes/` 即可：

```bash
cd ~/.gemini/config/plugins/xiaoguga-theme && git checkout -- themes/ && git pull
```

## 自定义维护

- **修改触发关键词或工具映射**：直接编辑 `scripts/set-pose.sh`，保存后立刻生效。
- **调整位置、大小或替换角色图**：
  1. 替换 `src/` 下的透明 PNG（`wave.png`、`code.png`、`read.png`、`tea.png`、`heart.png`、`excited.png`、`run.png`、`bow.png`），或修改 `scripts/build-assets.py` 顶部的 `PENGUIN_X`、`PENGUIN_Y`、`PENGUIN_SIZE`。
  2. 运行重新生成脚本（需安装 `pillow`）：
     ```bash
     python3 scripts/build-assets.py
     ```

## 目录结构

```text
xiaoguga-theme/
├── plugin.json                 # 插件清单
├── hooks.json                  # 生命周期 Hook 声明
├── themes/
│   ├── xiaoguga-light.json     # 浅色模式入口（沿用系统默认色）
│   └── xiaoguga-dark.json      # 深色模式入口（沿用系统默认色）
├── scripts/
│   ├── set-pose.sh             # 轻量状态切换脚本
│   └── build-assets.py         # 从 src/ 一键重新生成高清 SVG 与图标
├── assets/                     # 预构建高清状态 SVG 与插件图标
└── src/                        # 去元数据的 8 张高清透明源图
```
