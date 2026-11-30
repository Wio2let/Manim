import json
import sys
from fractions import Fraction
from pathlib import Path

import av
import numpy as np
from scipy.signal import lfilter

ROOT = Path(__file__).resolve().parent
MEDIA = ROOT / "media"
RATE = 48_000


def loudness(parts: list[np.ndarray]) -> float:
    energies = []
    for part in parts:
        # BS.1770 的 48 kHz K 加权与 400 ms 门控窗口。
        weighted = lfilter([1.5351248596, -2.6916961894, 1.1983928109],
                           [1, -1.6906592932, 0.7324807742], part)
        weighted = lfilter([1, -2, 1], [1, -1.9900474548, 0.9900722504], weighted)
        power = np.sum(weighted ** 2, axis=0)
        summed = np.concatenate(([0.0], np.cumsum(power)))
        windows = (summed[19200:] - summed[:-19200]) / 19200
        energies.extend(windows[::4800])
    energy = np.asarray(energies)
    absolute = energy[energy > 10 ** ((-70 + 0.691) / 10)]
    if not absolute.size:
        raise ValueError("音轨没有可测的旁白")
    gated = absolute[absolute > absolute.mean() * 0.1]
    return float(-0.691 + 10 * np.log10(gated.mean()))


def audio_samples(path: Path) -> np.ndarray:
    resampler = av.AudioResampler(format="fltp", layout="stereo", rate=RATE)
    chunks = []
    with av.open(str(path)) as source:
        if len(source.streams.video) != 1 or len(source.streams.audio) != 1 or source.streams.subtitles:
            raise ValueError(f"章节应只包含视频和音频：{path}")
        for frame in source.decode(audio=0):
            chunks.extend(f.to_ndarray() for f in resampler.resample(frame))
        chunks.extend(f.to_ndarray() for f in resampler.resample(None))
    if not chunks:
        raise ValueError(f"缺少章节旁白：{path}")
    return np.concatenate(chunks, axis=1)


def main() -> None:
    hd = "--hd" in sys.argv
    size, fps = ((1920, 1080), 60) if hd else ((854, 480), 15)
    per_frame = RATE // fps
    quality = "1080p60" if hd else "480p15"
    paths = [
        MEDIA / "videos" / ("main" if number == 4 else "full") / quality /
        ("Stage1V3BPE.mp4" if number == 4 else f"Chapter{number:02}.mp4")
        for number in range(1, 8)
    ]
    target = MEDIA / ("Stage1_V3_Complete_1080p60.mp4" if hd else "Stage1_V3_Revised_480p.mp4")
    temporary = target.with_suffix(".tmp.mp4")
    chapters = []
    frame_index = 0
    audio_parts = [audio_samples(path) for path in paths]
    before = loudness(audio_parts)
    gain = 10 ** ((-17.0 - before) / 20) if hd else 1
    if hd:
        for samples in audio_parts:
            samples *= gain
            peak = np.abs(samples)
            above = peak > 0.83
            # 平滑压下超过阈值的瞬态，并留出编码余量。
            samples[above] = np.sign(samples[above]) * (0.83 + 0.10 * np.tanh((peak[above] - 0.83) / 0.10))
    after = loudness(audio_parts)
    with av.open(str(temporary), "w", options={"movflags": "+faststart"}) as output:
        video = output.add_stream("libx264", rate=fps, options={"crf": "17", "preset": "veryfast"})
        video.width, video.height = size
        video.pix_fmt = "yuv420p"
        audio = output.add_stream("aac", rate=RATE)
        audio.layout = "stereo"
        audio.bit_rate = 160_000
        for number, (path, samples) in enumerate(zip(paths, audio_parts), 1):
            start = frame_index
            with av.open(str(path)) as source:
                for frame in source.decode(video=0):
                    if (frame.width, frame.height) != size:
                        raise ValueError(f"章节尺寸与输出设置不一致：{path}")
                    offset = (frame_index - start) * per_frame
                    frame.pts = frame_index
                    frame.time_base = Fraction(1, fps)
                    for packet in video.encode(frame):
                        output.mux(packet)
                    chunk = np.zeros((2, per_frame), dtype=np.float32)
                    data = samples[:, offset:offset + per_frame]
                    chunk[:, :data.shape[1]] = data
                    block = av.AudioFrame.from_ndarray(chunk, format="fltp", layout="stereo")
                    block.sample_rate = RATE
                    block.time_base = Fraction(1, RATE)
                    block.pts = frame_index * per_frame
                    for packet in audio.encode(block):
                        output.mux(packet)
                    frame_index += 1
            if samples.shape[1] > (frame_index - start) * per_frame + per_frame:
                raise ValueError(f"章节旁白比画面更长：{path}")
            chapters.append({"chapter": number, "start": start / fps, "end": frame_index / fps})
        for stream in (video, audio):
            for packet in stream.encode():
                output.mux(packet)
    temporary.replace(target)
    timeline_name = "v3_chapters_1080p.json" if hd else "v3_chapters_revised_480p.json"
    (MEDIA / timeline_name).write_text(json.dumps(chapters, indent=2), encoding="utf-8")
    print(f"LUFS: {before:.2f} -> {after:.2f}")
    print(target)


if __name__ == "__main__":
    main()
