# Stage 1 · 字符级 BPE V4

本样片实现已批准的十个拍点，读取 V3 的 Serena WAV、旁白清单和算法。实现位于本目录，V3 仍可独立运行。

在本目录用 PowerShell 执行：

```powershell
$env:STAGE1_V3_SILENT = '0'
uv run manim -ql --fps 15 --disable_caching --media_dir ../review_artifacts/stage1_bpe_v4/_render -o BPE_V4_Serena bpe.py BPEV4
```

预览与审查素材位于 `review_artifacts/stage1_bpe_v4/`。时间轴记录 WAV 的调度起点、实际时长、每个命名 cue 的实际发生时间及分镜目标偏移。
