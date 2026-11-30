# 阶段 1 · V3 Tokenizer

运行 `.\render_full_hd.bat` 生成第 1–7 章的 1080p、60 fps Serena 无字幕版。成片位于 `media/Stage1_V3_Complete_1080p60.mp4`，章节时间范围见 `media/v3_chapters_1080p.json`，拍点见各章时间轴。拼接时对整轨做响度统一处理，目标为 −17 LUFS。

想快速查看同一套动画时，运行 `.\render_full_preview.bat`，输出 `media/Stage1_V3_Revised_480p.mp4`。正式版使用 `‘ ’` 展示前导空格，并借用 BERT 的 `[CLS]`、`[SEP]` 演示序列边界。

## 单独预览第 4 章

双击 `render_preview.bat`，或在 PowerShell 执行 `.\render_preview.bat`。脚本使用项目内的本地 Qwen3-TTS 和 Manim 环境，生成 480p、15 fps 的 Serena 配音预览。运行 `.\render_preview.bat --silent` 可快速检查画面。

- 旁白稿在 `narration_script.md`，每个小节对应一段独立 PCM WAV。缓存、音色和实际时长记录于 `audio/04/manifest.json`。
- 音频和画面拍点的实际时序见 `media/bpe_timeline.json`。片段播完才开始下一拍。字幕关闭。
- 语料、扫描计数、并列选择、合并结果和推理序列在 `scenes/bpe_training.py`。前三个统计状态的符号数为 18、14、10，相邻对总次数为 14、10、6。右侧数字由当前语料计算。
- 预览位于 `media/videos/main/480p15/Stage1_V3_BPE_Serena.mp4`。本目录当前实现第 4 章，其余章节的制作要求记录在 V3 分镜中。
