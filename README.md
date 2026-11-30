# AI 技术教学视频项目（AI Education）

本项目通过数学推导、算法演示、架构解析和 Manim 动画讲解 AI 技术。教学路线涵盖机器学习基础、语言模型、多模态和模型优化等方向，并可持续扩展。项目范围和系列视觉规范见 [PROJECT_BRIEF.md](PROJECT_BRIEF.md) 和 [STYLE_GUIDE.md](STYLE_GUIDE.md)。

当前仓库的制作任务是 **Stage 1 · Tokenizer V4 视觉升级**。Tokenizer 课程涵盖 Unicode、UTF-8、字符级 BPE、Byte-level BPE、Embedding 和特殊 Token。V3 是稳定的七章版本，V2 保留为早期实现和分镜参考。

## 安装

在项目根目录打开 PowerShell。需要 Python 3.12 和 uv。

```powershell
uv sync --locked
```

第 4 章的数字排版使用 Manim 的 TeX 渲染，需要可调用的 LaTeX 和 dvisvgm。中文画面使用 Microsoft YaHei，等宽文字使用 Consolas。

## 渲染

仓库保留现行 V3 的 Serena WAV 旁白和配套清单。使用这些片段渲染时，无需安装语音合成模型或配置 API 密钥。

```powershell
Set-Location Stage1_Tokenizer_V3
uv run manim -ql main.py Stage1V3BPE
uv run manim -qh --fps 60 full.py Chapter01 Chapter02 Chapter03 Chapter05 Chapter06 Chapter07
uv run manim -qh --fps 60 main.py Stage1V3BPE
uv run python assemble_preview.py --hd
```

1080p 成片输出到 `Stage1_Tokenizer_V3/media/Stage1_V3_Complete_1080p60.mp4`。修改旁白后，可在项目内另行安装本地 Qwen3-TTS 0.6B CustomVoice，再运行 V3 的 `generate_audio.py` 重新合成。模型权重、运行环境和成片均为本地文件。

- `Stage1_Tokenizer_V3/` 存放现行场景、组件、旁白与运行脚本。
- `Stage1_Tokenizer_Manim_v2/` 存放早期场景、旁白与 V3 分镜。
- V3 的 `media/review-*.jpg` 和 `media/remaining-silent.jpg` 是视觉参考抽帧。
