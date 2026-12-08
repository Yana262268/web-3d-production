# 来源、专项技能与版本边界

本 Skill 依据用户提供的《交互式网页3D制作总汇.md》整理，并参考用户追加的 Three.js 技能清单。原文覆盖画面反查技术、资产到网页管线、三类场景、作者案例、专项工具、提示词及验收；这些内容已分别归入当前 references。

原文中的某个工作区版本、已经连接的 MCP、安装状态和机器路径仅是原文环境描述，不作为本 Skill 的目标机事实。原文引用的第三方网页与版本陈述也不自动成为已核验结论。

## 已核对的可选技能来源

本次整理读取了 CloudAI-X 仓库 README，以及 omer-metin 仓库 README 和目标技能目录/参考文件目录（2026-12-09）。没有将第三方 Skill 整包复制进来，也没有逐项复验其 API 示例。安装前仍需现场确认版本、许可和客户端目录。

### CloudAI-X/threejs-skills

[仓库](https://github.com/CloudAI-X/threejs-skills) 的 README 当前列出 **13 个主题**，不是早期清单中的 10 个。README 声明目标为 Three.js r186、R3F 9.8、Drei 10.7；这是仓库的版本声明，不表示本机已安装这些库，也不要求升级已有工程。

| Skill | 何时按需读取 |
| --- | --- |
| threejs-fundamentals | 场景、相机、renderer、Object3D、坐标与循环 |
| threejs-geometry | 内置几何、BufferGeometry、合并、实例、点线 |
| threejs-materials | PBR、混合、材质状态、自定义/节点材质 |
| threejs-lighting | 灯光、阴影、环境/HDR、光照强度 |
| threejs-textures | UV、颜色空间、纹理、render target、内存 |
| threejs-animation | 关键帧、骨骼、morph、AnimationMixer 与混合 |
| threejs-loaders | GLB/glTF、异步、压缩解码、加载与释放 |
| threejs-shaders | GLSL/ShaderMaterial，以及对应 WebGPU/TSL 路线 |
| threejs-postprocessing | Composer、Bloom、DOF 与对应渲染器输出链 |
| threejs-interaction | Raycaster、控制器、鼠标/触屏、选择 |
| threejs-performance | 帧成本、批次、像素成本、编译与显存 |
| threejs-react-three-fiber | 已有/用户指定 React 的场景集成与相容 Drei |
| threejs-asset-pipeline | glTF Transform、压缩与对应 loader 配置 |

选用示例：先 `fundamentals` 搭代表区域，导入资产时 `loaders`，调雾光时 `lighting`/`shaders`，需要后期才 `postprocessing`，出现瓶颈再 `performance`。不必将全部主题同时加入上下文。

仓库公布的可选安装入口：

```sh
npx skills add CloudAI-X/threejs-skills
```

CLI 会联网取得并执行软件，且可能询问目标 agent/安装范围。此命令没有在本次打包中执行；若用户要求安装，应先检查当前 CLI 帮助和目标客户端选项，并验证最终安装目录。不要假定命令默认安装到 Codex；也不要把它作为主 Skill 首次运行的自动步骤。

### omer-metin/skills-for-antigravity

[技能目录](https://github.com/omer-metin/skills-for-antigravity/tree/main/skills/threejs-3d-graphics) 已确认包含 `SKILL.md` 与 `references/`，参考目录包含 `patterns.md`、`sharp_edges.md`、`validations.md`。用户清单将其用于场景编排、shader、动画和 profiling；使用时再读实际正文及相应参考，不能单凭文件名认定全部能力已验证。

用户提供的选择性安装命令，作为可选示例保留：

```sh
npx -y skills add omer-metin/skills-for-antigravity --skill threejs-3d-graphics -y
```

该命令未在本次执行，CLI 选项未做运行验证；`-y` 会减少交互确认，优先查看帮助并明确目标客户端/安装范围。仓库 README 给出的手动目标是 Antigravity 全局 `~/.gemini/antigravity/global_skills/` 或项目 `.agent/skills/`；跨客户端使用不等于可用工具和权限也自动移植。

### 其他可选来源

- [greensock/gsap-skills](https://github.com/greensock/gsap-skills)：按需选择 core/timeline/scrolltrigger；镜头写入权仍由项目统一管理。
- Blender 的社区 Skill/MCP：先发现目标机实际服务器、工具和 Blender 版本。用“建门 → 检查铰链 → 打开 → GLB 导出 → 网页操作”的最小闭环验证后再扩大；不硬编码某服务器工具名。
- 原文中其他社区集合可作为搜索线索；不把某作者的安装声明、验证声明或工具命名转换成通用硬依赖。

## 实现与核对入口

| 工序 | 官方/项目入口 |
| --- | --- |
| Three.js API 与迁移 | [文档](https://threejs.org/docs/)、[示例](https://threejs.org/examples/)、[Migration Guide](https://github.com/mrdoob/three.js/wiki/Migration-Guide) |
| Blender → glTF | [Blender 手册](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html)、[Cycles 烘焙](https://docs.blender.org/manual/en/latest/render/cycles/baking.html)；按目标版本切换 |
| glTF 规范/验证 | [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html)、[Validator](https://github.com/KhronosGroup/glTF-Validator) |
| 压缩/检查 | [glTF Transform](https://gltf-transform.dev/)、[meshoptimizer](https://github.com/zeux/meshoptimizer)、[glTF Report](https://gltf.report/) |
| 相机/滚动 | [camera-controls](https://github.com/yomotsu/camera-controls)、[GSAP](https://gsap.com/docs/v3/) |
| React 场景 | [R3F](https://github.com/pmndrs/react-three-fiber)、[Drei](https://github.com/pmndrs/drei) |
| 碰撞/物理 | [three-mesh-bvh](https://github.com/gkjohnson/three-mesh-bvh)、[Rapier](https://rapier.rs/docs/) |
| 浏览器与发布 | [WebGL 最佳实践](https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices)、[减少动态](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion)、[Vite 部署](https://vite.dev/guide/static-deploy.html) |
| 轻量替代展示 | [model-viewer](https://modelviewer.dev/)、[Pannellum](https://pannellum.org/)；不替代用户明确要求的 Three.js 场景 |

网页链接用于补查，不是执行主流程的必需在线依赖。版本 API 和资产许可要按实际取得的版本核对。

## 原文案例索引

这些是用户资料中的参考出处，保留学习方向；本次未逐页重新核验，不宣称案例全部细节已验证，也不直接复制其资产。

- [Bruno Simon 门户场景](https://threejs-journey.com/lessons/creating-a-scene-in-blender)：烘焙场景叠加实时特效；[作品集源码](https://github.com/brunosimon/folio-2025)：世界、输入与内容入口。
- [Andrew Woan 3D 博物馆](https://tympanus.net/codrops/2025/04/08/3d-world-in-the-browser-with-blender-and-three-js/)：资产分组、烘焙、远景和轻量动态；[房间示例](https://github.com/andrewwoan/sooahs-room-folio)：微缩室内组织。
- [Stripe Globe](https://stripe.com/blog/globe)：尽早用完整可操作原型验证设计。
- [Slow Roads](https://web.dev/case-studies/slow-roads)：按瓶颈测量和画质分档。
- [Anderson Mancini 赛博朋克场景](https://tympanus.net/codrops/2023/03/22/cyberpunk-inspired-three-js-scene-with-javascript-and-blender/)：Blender 资产、动态灯与后期；[Windland](https://tympanus.net/codrops/2022/04/25/case-study-windland-an-immersive-three-js-experience/)：微缩交互、日夜与机位。
- [The Sleepers](https://tympanus.net/codrops/2026/07/10/the-sleepers-creating-an-atmospheric-webgl-experience-with-lightweight-techniques/)：高度雾、噪声与循环街区。
- [Blender 路径与 GSAP 画廊](https://tympanus.net/codrops/2026/07/07/building-a-scroll-driven-3d-gallery-using-a-blender-camera-path-with-three-js-and-gsap/)：美术路径接运行时滚动。
- [WebGPU 雨巷](https://github.com/R3DIANCE/threejs-cyberpunk)：可选的雨、反射、TSL 和碰撞研究路线。
