import sys

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


if __name__ == "__main__":
    model_path, voice, device, output = sys.argv[1:]
    model = Qwen3TTSModel.from_pretrained(
        model_path,
        device_map=device,
        dtype=torch.float32 if device == "cpu" else torch.bfloat16,
        attn_implementation="sdpa",
        local_files_only=True,
    )
    samples, rate = model.generate_custom_voice(
        text=sys.stdin.buffer.read().decode("utf-8"),
        language="Chinese",
        speaker=voice,
    )
    sf.write(output, samples[0], rate, subtype="PCM_16")
