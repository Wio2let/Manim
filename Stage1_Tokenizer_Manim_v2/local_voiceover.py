import os
import subprocess
from pathlib import Path

from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import SpeechService


class LocalVoiceover(SpeechService):
    def __init__(self, root: Path, voice: str) -> None:
        super().__init__()
        self.python = root / "venv" / "Scripts" / "python.exe"
        self.model = root / "models" / "Qwen3-TTS-12Hz-0.6B-CustomVoice"
        self.voice = voice
        self.device = os.getenv("STAGE1_TTS_DEVICE", "cuda:0")

    def generate_from_text(
        self,
        text: str,
        cache_dir: str | Path | None = None,
        path: str | Path | None = None,
        **kwargs: object,
    ) -> dict:
        directory = self.cache_dir if cache_dir is None else Path(cache_dir)
        spoken_text = remove_bookmarks(text)
        input_data = {
            "input_text": spoken_text,
            "service": "qwen3-tts-local",
            "model": self.model.name,
            "voice": self.voice,
        }
        cached = self.get_cached_result(input_data, directory)
        if cached and (directory / cached["original_audio"]).is_file():
            return cached

        filename = str(path) if path is not None else self.get_audio_basename(input_data) + ".wav"
        output = directory / filename
        temporary = output.with_suffix(".tmp.wav")
        subprocess.run(
            [
                str(self.python), str(Path(__file__).with_name("synthesize_local_voice.py")),
                str(self.model), self.voice, self.device, str(temporary.resolve()),
            ],
            input=spoken_text,
            encoding="utf-8",
            check=True,
        )
        temporary.replace(output)
        return {"input_text": text, "input_data": input_data, "original_audio": filename}
