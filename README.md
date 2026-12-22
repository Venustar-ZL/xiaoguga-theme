# 小咕嘎 (Xiaoguga) — Antigravity 对话陪伴主题插件

保持 Antigravity 原生默认配色（Default Light / Default Dark）不变，为 **新建对话首页（Home）** 提供 2.5K 无损绘本级晨光/星夜双场景壁纸，并在 **对话区输入框右上沿** 放置一只 Retina 高清毛绒企鹅 **小咕嘎**，通过跨平台生命周期 Hook 随对话语气、时间段与任务进度自动切换动作陪伴你。

## 效果特点

- **零改色、低干扰**：沿用系统默认配色与代码高亮，不干扰正文阅读与按钮操作。
- **2.5K 无损首页壁纸（Light / Dark 双场景）**：
  - 浅色模式：`home-light.webp`（`2688×1512` 无损），晨光山坡木栏杆与飘落花瓣，小咕嘎挥手迎接。
  - 深色模式：`home-dark.webp`（`2688×1512` 无损），星夜暖灯茶歇露台，弯月流星与远方灯火。
- **全比例像素级响应式贴边 + 丝滑多步态巡逻**：对话挂件采用 1:1 CSS 像素画布 + 右下角百分比锚点，内置多断点 `@media` 自动缩放，无论宽屏、窄分屏、矮屏还是高 DPI 缩放都稳定贴合输入框顶沿；待机、散步和重任务期间小咕嘎会在输入框上方**自动转身、匀速巡逻走动**（双帧头部锁齐平滑摆臂走路 + 开心蹦跳 + 好奇张望 + 弹性小跑）。
- **12 套高清源图 + 3 套分时段巡逻待机循环**（由 `hooks.json` + 跨平台 `scripts/set-pose.js` 驱动，同时支持 Windows / macOS / Linux）：

| 触发场景 / 互动口令 | 小咕嘎动作 | 交互行为 |
| :--- | :--- | :--- |
| 新建对话（白天 / 深夜 22:00–05:59） | 挥手打招呼 (`wave`) / 深夜打盹 (`sleep`) | 按时段自动切换 |
| 散步、走来走去、溜达、巡逻 | 6 段式多步态巡逻 (`stroll`)：摆臂散步→托腮张望→蹦跳→挥手→小跑 | 回复后持久保持 |
| 别走了、站住、乖乖坐好 | 回到右角坐好喝茶 (`tea`) | 回复后持久保持 |
| 夸奖、道谢、摸摸头、比心、抱抱 | 比心 + 三颗飘浮爱心 (`heart`) | 回复后持久保持 |
| 欢呼、太棒了、搞定、撒花、开心 | 跳跃欢呼 + 闪烁星光与音符 (`excited`) | 回复后持久保持 |
| 喝茶、休息、摸鱼、累了、下午茶 | 捧杯喝茶 + 袅袅热气 (`tea`) | 回复后持久保持 |
| 晚安、困了、打盹、熬夜、睡觉 | 闭眼打盹 + 飘浮 `Z z` (`sleep`) | 回复后持久保持 |
| 早安、你好、打招呼、唤「小咕嘎」 | 挥手 + 音符发夹飘起小音符 (`wave`) | 回复后持久保持 |
| 规划方案、思考、架构设计、托腮 | 歪头托腮 + 律动思考点与 `?` (`think`) | 思考任务 / 专属口令 |
| 读文件 / 搜索 / 提问查资料 | 捧书学习 + 专注星光 (`read`) | 工具联动 |
| 写代码 / 改文件 / 执行命令 | 敲电脑 + 双颗闪烁星光 (`code`) | 工具联动 |
| 启动子任务 / 浏览器 / 长任务加速 | 背着红书包狂奔 + 速度线与尘埃 (`run`) | 多轮工具自动升级 |
| 命令报错、取消或发「鞠躬 / 抱歉」 | 乖巧鞠躬 + 可爱小汗滴 (`bow`) | 异常反馈 / 专属口令 |
| 任务完成待机 / 发「自由活动」 | 上午 / 午后 / 深夜 3 套分时段待机循环 | 自动轮播 |

> 说明：受客户端渲染层安全限制，挂件响应的是对话与工具生命周期事件，无法响应未回车前的实时键盘输入或鼠标点击；输入框粘贴图片或输入多行草稿临时增高时，发完消息后挂件会重新完整贴合顶沿。

## 快速安装

### Windows (PowerShell)

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.gemini\config\plugins" | Out-Null
git clone https://github.com/Venustar-ZL/xiaoguga-theme.git "$env:USERPROFILE\.gemini\config\plugins\xiaoguga-theme"
```

### macOS / Linux

```bash
mkdir -p ~/.gemini/config/plugins
git clone https://github.com/Venustar-ZL/xiaoguga-theme.git ~/.gemini/config/plugins/xiaoguga-theme
```

> 跨平台 Hook 使用 Node.js 运行（`node scripts/set-pose.js`），请确保 `node` 在系统 `PATH` 中。

安装完成后：
1. 在 Antigravity 中打开 **Settings > Appearance > Preset**（或在 **Plugins > Installed > 小咕嘎** 卡片点击 **Apply**），选择 **`小咕嘎`**（浅色/深色均支持）。
2. 如桌面端插件缓存未即时刷新，刷新界面或重启一次客户端即可加载预设与 `hooks.json`。

### 更新到最新版本

由于运行期间 Hook 会动态切换 `themes/` 指向的状态文件，拉取更新前先复位 `themes/` 即可：

```bash
cd ~/.gemini/config/plugins/xiaoguga-theme && git checkout -- themes/ && git pull
```

## 自定义维护

- **修改触发关键词、时段或工具映射**：直接编辑 `scripts/set-pose.js`，保存后立刻生效。
- **微调挂件位置、尺寸或替换角色图**：
  1. 替换 `src/` 下的透明 PNG，或修改 `scripts/build-assets.py` 顶部的 `PENGUIN_SIZE`、`RIGHT_OFFSET`、`BOTTOM_OFFSET`（单位均为精确 CSS px）。
  2. 运行重新生成脚本（需安装 `pillow`）：
     ```bash
     python scripts/build-assets.py
     ```

## 目录结构

```text
xiaoguga-theme/
├── plugin.json                   # 插件清单（含快捷互动开场词）
├── hooks.json                    # 跨平台生命周期 Hook 声明
├── themes/
│   ├── xiaoguga-light.json       # 浅色模式入口（默认色 + 浅色首页壁纸 + 对话挂件）
│   └── xiaoguga-dark.json        # 深色模式入口（默认色 + 深色首页壁纸 + 对话挂件）
├── scripts/
│   ├── set-pose.js               # 跨平台状态切换脚本（Windows/macOS/Linux）
│   ├── set-pose.sh               # 原始 POSIX Shell 版本备份
│   └── build-assets.py           # 从 src/ 一键重新生成高清 SVG、图标并校验首页壁纸
├── assets/                       # 11 套动作/散步 SVG、3 套分时段巡逻待机 SVG、2.5K 无损首页壁纸与图标
└── src/                          # 去元数据的 12 张高清透明源图（含对齐的双帧迈步图）
```
