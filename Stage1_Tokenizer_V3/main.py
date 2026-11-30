import json
import math
import os
from contextlib import contextmanager
from pathlib import Path

from manim import MovingCameraScene, config

from components.token_box import BACKGROUND
from generate_audio import AUDIO, duration, narration
from scenes.bpe_training import play_bpe_training


class Stage1V3BPE(MovingCameraScene):
    audio_directory = AUDIO
    script_name = "narration_script.md"
    prefix = "4_"
    timeline_name = "bpe_timeline.json"
    chapter = staticmethod(play_bpe_training)

    def construct(self) -> None:
        self.camera.background_color = BACKGROUND
        self.wide_frame = self.camera.frame.copy()
        self.narrated = os.getenv("STAGE1_V3_SILENT") != "1"
        self.timeline = []
        if self.narrated:
            script = narration(self.script_name)
            manifest_path = self.audio_directory / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.clips = {}
            for key, line in script.items():
                if not key.startswith(self.prefix):
                    continue
                clip = self.audio_directory / f"{key}.wav"
                entry = manifest.get(key, {})
                if entry.get("text") != line or entry.get("voice") != "Serena" or not clip.is_file():
                    raise RuntimeError(f"旁白缺失或稿件已更新，请先生成音频：{key}")
                self.clips[key] = (clip, duration(clip))
        self.chapter(self)
        if self.narrated:
            path = Path(config.media_dir) / self.timeline_name
            path.write_text(json.dumps(self.timeline, ensure_ascii=False, indent=2), encoding="utf-8")

    @contextmanager
    def beat(self, key: str):
        start = self.time
        # 音频播完后保留 0.3 秒，给下一拍留出间隔。
        if self.narrated:
            clip, seconds = self.clips[key]
            self.add_sound(str(clip))
        else:
            seconds = 0
        self.beat_start = start
        self.beat_seconds = seconds
        self.cues = []
        self.cue("起点")
        yield
        visual_end = self.time
        remaining_frames = math.ceil((start + seconds + 0.3 - self.time) * config.frame_rate - 1e-6)
        if remaining_frames > 0:
            self.wait(remaining_frames / config.frame_rate)
        self.timeline.append({
            "beat": key, "audio_start": start, "audio_seconds": seconds,
            "visual_end": visual_end, "beat_end": self.time, "cues": self.cues,
        })

    def cue(self, name: str, fraction: float = 0) -> None:
        target = self.beat_start + fraction * self.beat_seconds
        frames = math.ceil((target - self.time) * config.frame_rate - 1e-6)
        if frames > 0:
            self.wait(frames / config.frame_rate)
        self.cues.append({"name": name, "time": self.time})

    def focus(self, x: float, y: float, width: float, time: float = 0.7) -> None:
        self.play(self.camera.frame.animate.set(width=width).move_to([x, y, 0]), run_time=time)

    def widen(self, time: float = 0.7) -> None:
        self.play(self.camera.frame.animate.move_to(self.wide_frame).set(width=self.wide_frame.width), run_time=time)
