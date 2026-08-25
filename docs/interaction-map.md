# Koe 与 Codex 的互动映射

| 用户或 Codex 状态 | Koe 的动作 | 精灵行 |
|---|---|---|
| 点击 Koe | 抬起前爪回应 | `waving` |
| 拖向右侧 | 向右小跑 | `running-right` |
| 拖向左侧 | 向左小跑 | `running-left` |
| 鼠标移动 | 头和视线跟随 16 个方向 | `look-row-9/10` |
| 长时间空闲 | 呼吸、眨眼、闭眼打盹 | `idle` |
| Codex 正在执行任务 | 专注活动 | `running` |
| Codex 需要输入或审批 | 等待并吸引注意 | `waiting` |
| Codex 完成任务 | 开心提示主人查看 | `review` |
| Codex 失败、取消或受阻 | 失落反应 | `failed` |

点击、拖动、鼠标跟随和任务状态切换由 Codex 桌面版 Pets 运行时负责，素材包提供对应动作。
