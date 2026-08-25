# Koe Codex 桌面宠物

把真实宠物照片和短视频做成可以点击、拖动、睡觉、跟随鼠标，并响应 Codex 任务状态的桌面宠物。

![我把我的狗做成了 Codex 宠物](assets/xiaohongshu/01-cover.png)

Koe 是一只白色比熊。最终形象由主人亲自确认；公开仓库不包含原始照片和视频。

## 互动

| 操作或状态 | Koe 的动作 |
|---|---|
| 点击 Koe | 抬起前爪回应 |
| 向左或向右拖动 | 朝对应方向小跑 |
| 长时间空闲 | 呼吸、眨眼、闭眼打盹 |
| 移动鼠标 | 头和视线跟随 16 个方向 |
| Codex 正在工作 | 显示专注动作 |
| Codex 等待输入 | 提醒主人处理 |
| Codex 完成任务 | 开心提示可以回来查看 |
| Codex 受阻 | 显示失败或受阻状态 |

![Koe waving](assets/demo/waving.gif)
![Koe running](assets/demo/running-right.gif)
![Koe waiting](assets/demo/waiting.gif)
![Koe review](assets/demo/review.gif)

## 竖版演示视频

[下载 1080 × 1440 小红书 MP4](assets/video/koe-codex-pet-xhs.mp4)

视频长 16.3 秒，依次展示点击、拖动、空闲打盹、鼠标跟随、等待回复和任务完成提醒。视频帧和 GIF 都直接来自最终去绿边图集。

## 安装

需要支持 Pets 的 Codex 桌面版。在 Windows PowerShell 中运行：

~~~powershell
.\scripts\install-koe.ps1
~~~

如果你的 Codex Home 在自定义位置：

~~~powershell
.\scripts\install-koe.ps1 -CodexHome "D:\Codex\_home"
~~~

然后打开 Codex 的 Settings > Pets，刷新并选择 Koe。

也可以手动把 pet/koe 复制到：

~~~text
$CODEX_HOME/pets/koe
~~~

## 验证

安装包是 Codex Pet v2：

- 8 列 × 11 行
- 每格 192 × 208
- 总尺寸 1536 × 2288
- 透明 WebP
- 9 组标准状态
- 16 个鼠标跟随方向
- spriteVersionNumber: 2

运行公开验证器：

~~~powershell
python .\scripts\verify_pet.py .\pet\koe
~~~

## 自己做一只

完整方法见 [制作方法](docs/method.md)。如果希望 Codex 按步骤带着做，可使用中文 Skill：

- [Skill 源文件](skill/turn-pet-into-codex-pet/SKILL.md)
- [可上传 ZIP](release/turn-pet-into-codex-pet.zip)

Skill 包含：

- 没有侧面照时的素材补全方法
- 全量素材覆盖表
- 主人确认与主形象锁定
- 可选的独立 Agent 对照检查
- 9 组动作和 16 个视线方向
- 确定性图集组装与验证
- 本机安装、GitHub 开源与小红书发布检查

用户要求停止 Agent 审查时，以主人确认的形象为准，只保留确定性的技术检查。

## 小红书素材

assets/xiaohongshu 内含 9 张 1080 × 1440 配图：

1. 封面
2. 三张 2 × 3 动作页
3. 一张 2 × 2 四向页
4. 形象设计图
5. 制作流程图
6. 互动映射图
7. 8 × 11 图集结构图

文案与 5 个备选标题见 [小红书帖子](xiaohongshu/post.md)。正文检查：

~~~powershell
python .\scripts\check_xhs_post.py .\xiaohongshu\post.md
~~~

## 目录

~~~text
pet/koe/                         可安装的 pet.json 与 spritesheet.webp
skill/turn-pet-into-codex-pet/   中文制作 Skill
release/                         Skill ZIP
docs/                            方法、交互映射与隐私说明
assets/demo/                     各状态 GIF
assets/xiaohongshu/              9 张竖版发布素材
assets/video/                    1080 × 1440 演示 MP4
xiaohongshu/                     正文与标题备选
scripts/                         安装、验证和排版脚本
~~~

## 隐私与许可

- 原始宠物照片和视频不会提交到公开仓库。
- Skill 不读取 Cookie、账号凭证或平台令牌，也不自动发帖。
- 代码、文档和通用 Skill 使用 [MIT License](LICENSE)。
- Koe 专属形象与动画素材见 [ASSET_LICENSE.md](ASSET_LICENSE.md)。
