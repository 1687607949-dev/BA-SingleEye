# BA Single-Eye Meme · 单眼滑动动画制作工程

一个用 ChatGPT 辅助制作的《蔚蓝档案》单眼特写 Meme 工程。通过分层眼球、固定虹膜、可缩放内瞳、人物漂移以及节拍切换实现动画。生成式 AI 只用于原始头像的保真高清化；虹膜重绘、眼裂处理与最终视频合成主要使用代码。最终交付为 V3，辉光实验未采用。

> **许可**：代码 MIT（见 [LICENSE](LICENSE)）· 角色素材、音频与成片不属于 MIT 覆盖范围（见 [NOTICE.md](NOTICE.md)）。

## 最终规格

- 1080 × 1440，60 FPS，808 帧，约 13.47 秒。
- 26 套正式角色素材，30 个镜头（4 次返场）；27 套虹膜，其中 Momoi 为备用，不在 V3 的时间轴中。
- 固定屏幕虹膜中心 (500, 793)，可见完整虹膜设计宽度 306 px；512 × 512 RGBA 素材，标准外轮廓 432 × 486，内瞳缩放中心 (256, 256)。
- 虹膜外轮廓不移动、不缩放、不旋转；只有独立内瞳按旧工程曲线缩放。人物、眼裂遮罩、眼睑阴影同步漂移。
- 最终采用深色羽化眼睑阴影，保留原版节奏、片头片尾与音轨。

## 六步制作方法

1. **收集角色头像。** 选择正面或近正面、单眼无遮挡、表情适合特写的素材；优先高分辨率官方立绘，保存原始文件与角色名映射。
2. **GPT 保真高清化。** 单张逐张处理，使用 [高清化提示词](docs/HD-PRESET.md)，强化原有睫毛与线条，但不增加细节。
3. **进一步高分放大。** 使用你熟悉的在线超分工具或本地超分；本工程将约 1254 × 1254 的高清重绘图再放大 4 倍至 5016 × 5016。保持长宽比，不使用过强锐化。
4. **让 GPT 用代码重绘虹膜。** 根据每个角色的原始眼睛，利用 SVG 路径、渐变、几何形状重绘完整虹膜；将内瞳单独输出为透明图层。
5. **让 GPT 精细抠掉原眼球。** 逐张描绘眼裂实际内缘，清除旧虹膜并补全眼白和眼睑阴影。先看路径图，再看补白测试，最后检查高清成品。不能用一个椭圆遮罩批量套用。
6. **让 GPT 根据设想制作视频。** 提供参考视频、音频、切换点、运动要求和素材包，用 Python/OpenCV/FFmpeg 合成；先测试少量帧、鼠标跟随和几个角色的动态片段，再制作全片。

更多操作说明见 [详细制作流程](docs/WORKFLOW.md) 与 [动画参数](docs/ANIMATION.md)。

## 本仓库包含什么

| 目录 | 是否包含 | 说明 |
|---|---|---|
| `src/` `docs/` `config/` `legacy/` | ✅ | 渲染器、制作文档、逐角色参数、历史脚本 |
| `assets/irises/` | ✅ | 30 套虹膜素材（27 角色 + 备用） |
| `assets/audio/` | ✅ | 原工程音轨 |
| `examples/` `output/` | ✅ | 检查图、三角色鼠标跟随 HTML、V3 成片 |
| `assets/characters/` | ❌ | 26 角色的眼部底图 `clean.png`、遮罩、阴影、坐标 |
| `assets/source/` | ❌ | 高清重绘图与 4× 超分图 |

**因此本仓库不能直接渲染出成片**：`src/render.py` 第 13 行读取 `assets/characters/01/clean.png`，
缺这两个目录会直接报错。仓库定位是**代码与制作方法的公开存档**，素材分包体积过大未纳入。
要复现请自备对应素材；`src/verify_assets.py` 可以用来检查缺了哪些文件。

## 本地运行

需要 Python 3.10+、FFmpeg（含 libx264）、CairoSVG 所需的 Cairo 本地库。Windows 若 CairoSVG 无法加载 Cairo，可安装对应运行库，或使用 WSL。建议安装 DejaVu Sans Bold；也可设置环境变量 `BA_FONT` 指向本机已有的粗体字体（不随项目分发字体）。

将核心包、全部素材分包解压到同一个父目录，合并 `BA-SingleEye-OpenSource/` 目录；各分包是独立 ZIP，不是需要拼接的分卷。进入项目根目录执行：

```bash
python -m pip install -r requirements.txt
python src/verify_assets.py
python src/render.py --preview 180 --output output/test.png
python src/render.py --no-audio --start 162 --end 190 --output output/test.mp4
python src/render.py --output output/rebuilt.mp4
```

`--no-audio` 可以静音输出；`--audio PATH` 可指定自有授权音频。换音频时需自行修改 `config/timeline.json` 的切换帧。分段渲染使用 `--start`（包含）与 `--end`（不包含），可自行用 FFmpeg 拼接同参数视频段。`--crf` 和 `--preset` 调节编码质量与速度。测试默认保留原分辨率。

## 目录

```text
BA-SingleEye-OpenSource/
  README.md
  requirements.txt
  config/            # 时间轴、速度曲线、阴影、角色映射、逐角色描绘路径
  src/               # 整理后的可移植渲染器、素材检查与 SVG 重建工具
  docs/              # 制作方法、中文/英文提示词、参数及授权说明
  assets/
    characters/     # 01–26：验收底图、遮罩、阴影、坐标、检查图
    irises/         # 01–27：虹膜/内瞳 PNG 和 SVG，含额外参考图
    source/         # 高清重绘图和 4× 超分图（不是最初下载的原始官方头像）
    audio/          # 原工程音轨（第三方素材）
  legacy/            # 保留实际历史代码，供学习和查阅；非默认运行入口
  examples/          # 成片检查图、三角色鼠标跟随 HTML、重建测试
  output/            # 原始最终 V3 成片
```

`src/render.py` 从原实际渲染代码整理而成，直接读取已验收资产和真实曲线，无需依赖 ChatGPT 会话路径。V3 成片是原始文件；整理版渲染器使用 V3 名字直接绘制字幕，而原 V3 的最终补字是后期覆盖，因此重新渲染不保证逐像素、逐字形或编码字节完全相同。此整理版仅完成素材核验和选帧/短段测试，不声称已再次完整渲染808帧。部分早期批次没有保留全部中间路径检查图；有的旧版本局部修复不是纯 SVG，最终 PNG 遮罩才是权威资产。

## 开源发布注意

代码与制作方法可作为公开仓库的主体。角色立绘、其 AI 重绘、虹膜参考截图、视频及音乐可能涉及第三方版权；请先确认适用的二创规定和再分发授权，不要默认把它们纳入代码许可证。代码部分已按 **MIT** 发布，见 [LICENSE](LICENSE)；角色立绘、衍生重绘、音频与成片的权利状态不同，不在 MIT 覆盖范围内，详见 [NOTICE.md](NOTICE.md)。`Miyako` 等字幕沿用最终成片，其中 Miyako 曾为暂定识别，发布前可复核。详见 [授权与发布](docs/RELEASE.md)。

参考视频：https://www.bilibili.com/video/BV1UR1JzKEBn/ （作为制作参考，不是本项目授权来源）。

## 分包与素材恢复

素材分包保留 `assets/source/hd/`（高清重绘）及 `assets/source/4x/`（超分图）的原文件名。`config/camera-original.json` 是历史镜头参数表。需要旧脚本指定的压缩包时，可按它们要求的文件名重新打包原始源图，或调整历史脚本读取路径；正式渲染器无需这一过程。
