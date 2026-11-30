# Stage 1 Tokenizer — Manim 修正版

本版针对你发来的渲染截图修复了三个主要问题：

1. **单字符被放大**：旧版对 Token 文本无条件调用 `scale_to_fit_width()`。像 `l`、`I`、`.` 这种窄字符会被放大到填满整个框，导致字符冲出边框。新版 `fit_text()` 只缩小、绝不放大。
2. **缺字方框**：旧版使用 `Ġ`，但部分 Windows 字体没有这个字形。新版改用 ASCII 教学标记 `SP+`，并明确说明它只是示意，不是所有 Tokenizer 的标准拼写。
3. **排版溢出与动画残影**：标题、卡片和 Token 文本增加宽高限制；不同子对象数量的 VGroup 不再直接 `Transform`，改用淡出/淡入，避免留下放大的残影。

## 内容

- Unicode、UTF-8 与字节数
- Tokenizer 常见流水线
- BPE 频率统计和逐轮合并
- Byte-level BPE
- Vocabulary、Token ID 与 Embedding
- 特殊 Token 与消息结构
- 全链路回顾

本动画中的 Token ID、示例词表和消息标记均为教学示例，不应视为 DeepSeek-V4.1-Flash 的真实 Tokenizer 词表或协议定义。

## 1. 安静版渲染

在本目录打开 PowerShell：

```powershell
uv run manim -pql stage1_tokenizer.py Stage1Tokenizer --disable_caching
```

确认布局正常后渲染 1080p：

```powershell
uv run manim -pqh stage1_tokenizer.py Stage1Tokenizer --disable_caching
```

如果你原本是通过 `manim` 命令直接运行，而不是 `uv run manim`，就把命令开头替换为 `manim`。

## 2. 添加本地普通话配音

双击 `render_voiceover.bat`，或在 PowerShell 运行 `.\render_voiceover.bat`。脚本使用项目根目录 `.local\qwen3-tts` 中的 Qwen3-TTS 0.6B CustomVoice，默认选用 Serena 音色和 CUDA，可离线渲染。旁白字幕已关闭。

- `STAGE1_TTS_ROOT`：模型和配音环境目录，可覆盖项目内的默认路径。
- `STAGE1_TTS_VOICE`：预设音色，默认 `Serena`。
- `STAGE1_TTS_DEVICE`：推理设备，默认 `cuda:0`，也可设为 `cpu`。

中文讲解可试 `Serena`（温柔女声）、`Uncle_Fu`（低沉男声）、`Dylan`（京腔男声）和 `Eric`（川普男声）。还可以选 `Ono_Anna`（日语俏皮女声）、`Sohee`（韩语女声）、`Ryan` 和 `Aiden`（英语男声）。后四种用来读普通话时，建议先试听发音。

```powershell
$env:STAGE1_TTS_VOICE = 'Vivian'
.\render_voiceover.bat
```

配音版默认输出为 `media/videos/stage1_tokenizer/1080p30/Stage1Tokenizer_Serena_Editor.mp4`。切换音色会生成独立的视频文件和旁白缓存。旁白文本放在 `narration_script.md`，代码中有对应的 8 段旁白。

### 配音同步方式

代码使用 `with self.voiceover(text="..."):` 把每个章节的动画包起来。旁白比动画长时，画面会保留该章节的末帧。下一章出现时，上一章的对象同步淡出。

插件会缓存生成的语音，修改旁白文本后会生成新的语音缓存。官方安装说明建议渲染时加 `--disable_caching`，本项目的 bat 脚本已包含该参数。

## 3. 输出位置

通常位于：

```text
media/videos/stage1_tokenizer/1080p30/Stage1Tokenizer.mp4
```

## 4. 字体

默认：
- 中文：Microsoft YaHei
- 英文/代码：Consolas

如果你的 Windows 没有这些字体，请修改 `stage1_tokenizer.py` 顶部的 `FONT` 和 `MONO`。常见替代字体包括 Microsoft YaHei UI、Arial、Cascadia Mono。

## 5. 如果仍有问题

先用低质量渲染检查布局：

```powershell
uv run manim -pql stage1_tokenizer.py Stage1Tokenizer --disable_caching
```

如果报错，把完整 traceback 和出问题的时间点截图发来。当前交付的是已做 Python 语法检查的源码工程；我没有在本执行环境中安装 Manim，因此没有声称已在这里渲染验证 MP4。

