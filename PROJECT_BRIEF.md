# 项目简报

本项目用 Manim Community Edition 制作 AI 技术教学视频。当前阶段为 **Stage 1 Tokenizer V4 视觉升级**。V4 沿用已批准的教学逻辑和 Serena 旁白，优先改进算法动作、空间布局与镜头引导。

## 仓库与基线

- GitHub 仓库为 `Wio2let/Manim`。现行 V3 稳定基线为 `origin/manim-import` 的 `6d2261b`。远端 `main` 另有独立的初始化历史。
- V4 在 `stage1-tokenizer-v4` 分支开发。V3 源码、旁白和素材必须完整保留。V4 的实现和产物应与稳定基线隔离。
- V3 正式版包含七章，无回顾章、无字幕。画面以 `‘ ’` 表示前导空格，第七章借用 `[CLS]` 和 `[SEP]` 展示序列边界。沿用这些约定，教学修改须经确认。

## 文件入口

- `Stage1_Tokenizer_V3/` 含场景、可复用组件、旁白、WAV、渲染入口和视觉抽帧。主要入口为 `main.py`、`full.py` 和该目录的 README。
- `Stage1_Tokenizer_Manim_v2/` 保留早期实现与 `V3_storyboard.md`，作为历史与教学参考。当前七章版涉及的最新改动以上一轮用户已确认的要求及 V3 旁白为准。
- `pyproject.toml`、`uv.lock` 和根目录 README 说明依赖及 uv 环境。
- 当前仓库中的配音文档名为 `narration_script.md` 和 `narration_remaining.md`。正式 V4 分镜与旁白若另行批准，以批准版本为准。
