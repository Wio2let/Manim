import json
import os
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIO = ROOT / "audio" / "04"


def narration(filename: str = "narration_script.md") -> dict[str, str]:
    sections = (ROOT / filename).read_text(encoding="utf-8").split("\n## ")[1:]
    return {section.splitlines()[0]: section.partition("\n")[2].strip() for section in sections}


def duration(path: Path) -> float:
    with wave.open(str(path)) as clip:
        return clip.getnframes() / clip.getframerate()


def main() -> None:
    import soundfile
    import torch
    from qwen_tts import Qwen3TTSModel

    remaining = "--remaining" in sys.argv
    directory = AUDIO.parent / "remaining" if remaining else AUDIO
    directory.mkdir(parents=True, exist_ok=True)
    manifest = directory / "manifest.json"
    existing = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {}
    script = narration("narration_remaining.md" if remaining else "narration_script.md")
    existing = {key: entry for key, entry in existing.items() if key in script}
    model = None
    for beat, text in script.items():
        wav = directory / f"{beat}.wav"
        if wav.is_file() and existing.get(beat, {}).get("text") == text:
            continue
        if model is None:
            model_path = ROOT.parent / ".local" / "qwen3-tts" / "models" / "Qwen3-TTS-12Hz-0.6B-CustomVoice"
            device = os.getenv("STAGE1_TTS_DEVICE", "cuda:0")
            model = Qwen3TTSModel.from_pretrained(
                str(model_path), device_map=device,
                dtype=torch.float32 if device == "cpu" else torch.bfloat16,
                attn_implementation="sdpa", local_files_only=True,
            )
        samples, rate = model.generate_custom_voice(text=text, language="Chinese", speaker="Serena")
        staging = wav.with_suffix(".tmp.wav")
        soundfile.write(staging, samples[0], rate, subtype="PCM_16")
        seconds = duration(staging)
        if seconds <= 0:
            raise ValueError(f"音频为空：{beat}")
        staging.replace(wav)
        existing[beat] = {"text": text, "voice": "Serena", "seconds": seconds}
        tmp_manifest = manifest.with_suffix(".tmp")
        tmp_manifest.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp_manifest.replace(manifest)
        print(f"{beat} Serena {seconds:.2f}s", flush=True)


if __name__ == "__main__":
    main()
