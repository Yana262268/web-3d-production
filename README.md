# 3D 交互网页建模工具合集

`web-3d-production` 是面向 Codex 的中文 Skill，帮助你把参考图推进为可编辑的 3D 资产与可交互网页，覆盖 Blender 建模、GLB 导出、Three.js、镜头交互、性能检查和交付验收。

适合制作 3D 作品集、微缩房间、室内外导览和场景交互，也能单独用于建模、材质交接、画面排错或离线 HTML 打包。包内包含 **1 个主 Skill、7 份专项参考、16 组提示词模板和 1 个检查脚本**。

## 快速开始

在 Codex 中提出安装请求：

```text
请使用 skill-installer，从 GitHub 仓库 Yana262268/web-3d-production
安装根目录的 Skill，名称设为 web-3d-production。
```

安装后，在下一轮对话中调用：

```text
使用 $web-3d-production，按我上传的参考图制作一个可交互的微缩房间。
先检查当前工程和本机工具，确定主机位、资产分组和必要交互。
先做通一个代表区域，再扩展完整场景。
交付可编辑模型、GLB、网页项目、实际截图和验证记录。
```

请附上参考图，并说明工程位置、目标设备和需要的交付格式。更多可直接复制的用法见 [16 组提示词模板](references/prompt-templates.md)。

### 手动安装到 Codex

需要 Git；以下为 macOS / Linux 命令。目标目录必须尚不存在，已有安装请先检查并备份。

```sh
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/Yana262268/web-3d-production.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/web-3d-production"
```

确认目标目录内有 `SKILL.md`，然后在下一轮对话中使用 `$web-3d-production`。

## 能做什么

| 任务 | 主要内容 |
| --- | --- |
| 参考图到模型 | 拆解轮廓、比例、空间和光向，先灰模再细化 |
| Blender 到网页资产 | 活动节点、枢轴、UV、PBR、烘焙、动画和 GLB 导出 |
| 场景画面 | 灯光、阴影、雾、发光、后期、水、风和粒子 |
| 镜头与操作 | 热点、切机位、滚动叙事、自由漫游、可重复道具动作 |
| 优化与排错 | 模型压缩、加载、帧成本、材质差异和资源缺失 |
| 验收与交付 | 最终网页截图、交互路线、设备记录、静态站点或离线 HTML |

## 工作方式

```mermaid
flowchart LR
    A[参考与灰模] --> B[可编辑资产]
    B --> C[材质与烘焙]
    C --> D[GLB 与资产检查]
    D --> E[网页画面与交互]
    E --> F[设备验证与交付]
```

先让一个代表资产完成真实加载、点击和切镜头，再扩展整个场景。轮廓、比例与接地通过后，再补光影和细节；交付时区分已经实现、已经运行验证和尚未测试的内容。

只需独立模型时，可以这样调用：

```text
使用 $web-3d-production，按参考图在 Blender 中制作这个道具。
先对齐轮廓、比例和接地，再处理 UV、材质和活动部件。
交付可编辑 .blend、网页可用 GLB、固定机位截图和资产报告。
本次只做模型与必要导出验证。
```

## 环境与依赖

阅读和调用 Skill 无需 Python。检查脚本需要 **Python 3.8+**，仅使用标准库。

具体制作需要相应的本机工具：例如 Blender、浏览器、网页项目的 Node.js 环境，以及可用的工具连接。Skill 会先检查实际环境，沿用已有工程和版本；它本身不安装 Blender、不启动 MCP，也不附带 Three.js 或其他第三方运行库。

这是一个主 Skill，内含流程与参考，并非把所有专项工具一起安装。文档中提到的其他 Skill、社区项目和素材均按需选择，来源见 [来源与专项技能](references/sources-tools.md)。

## GLB / HTML 检查脚本

进入本仓库目录后运行，将示例输入路径替换为实际文件路径：

```sh
# 查看参数
python3 scripts/inspect_delivery.py --help

# 检查 GLB 元数据，报告输出到终端
python3 scripts/inspect_delivery.py glb ./assets/scene.glb

# 检查 HTML 依赖线索，保存 JSON 报告
python3 scripts/inspect_delivery.py html ./dist/scene.html \
  --output ./evidence/offline-report.json
```

脚本读取输入，不联网、不执行模型或网页中的代码。指定 `--output` 时才写入报告，且不能覆盖输入文件。

- **GLB 模式**：列出节点、动画、材质、几何计数、扩展和外部 URI；不解压几何，也不替代 Khronos Validator 或外观检查。
- **HTML 模式**：列出静态资源和动态加载线索；不能证明网页断网可用，仍需浏览器实际运行。
- **退出码**：`0` 表示报告生成成功，报告仍可能有警告；`2` 表示输入不可读或格式有误。

## 文件导航

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | 触发条件、整体流程和质量关口 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 展示名称和默认提示词 |
| [assets-pipeline.md](references/assets-pipeline.md) | 参考分析、建模、UV、烘焙与 GLB |
| [rendering-effects.md](references/rendering-effects.md) | 材质、灯光、雾、发光和自然动态 |
| [camera-interaction.md](references/camera-interaction.md) | 镜头、热点、动画与输入 |
| [validation-delivery.md](references/validation-delivery.md) | 性能、排错、运行验证与离线交付 |
| [scene-recipes.md](references/scene-recipes.md) | 户外雾海、微缩房间和暗场灯光 |
| [prompt-templates.md](references/prompt-templates.md) | 16 组使用模板与一页配置表 |
| [sources-tools.md](references/sources-tools.md) | 官方文档、社区项目、案例及版本边界 |
| [inspect_delivery.py](scripts/inspect_delivery.py) | GLB / HTML 静态预检查 |

## 参与改进

欢迎通过 Issue 反馈问题，或提交文档、模板和检查脚本的改进。反馈请附工具版本、复现步骤、预期结果和实际结果；修改脚本时请提供对应的输入示例与检查结果，避免上传私密素材或凭据。

## 许可证与来源

本仓库采用 [MIT License](LICENSE)。文档链接到的第三方软件、素材、案例和其他 Skill 各自遵循其原有许可证；本仓库的许可不替代这些项目的授权。

原始制作流程与案例出处整理在 [来源与专项技能](references/sources-tools.md)。
