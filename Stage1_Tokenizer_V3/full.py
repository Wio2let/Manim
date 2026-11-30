from generate_audio import AUDIO
from main import Stage1V3BPE
from scenes.remaining import opening, utf8, pipeline, byte_bpe, embedding, special


class Chapter01(Stage1V3BPE):
    audio_directory = AUDIO.parent / "remaining"
    script_name = "narration_remaining.md"
    prefix = "1_"
    timeline_name = "chapter01_timeline.json"
    chapter = staticmethod(opening)


class Chapter02(Chapter01):
    prefix = "2_"
    timeline_name = "chapter02_timeline.json"
    chapter = staticmethod(utf8)


class Chapter03(Chapter01):
    prefix = "3_"
    timeline_name = "chapter03_timeline.json"
    chapter = staticmethod(pipeline)


class Chapter05(Chapter01):
    prefix = "5_"
    timeline_name = "chapter05_timeline.json"
    chapter = staticmethod(byte_bpe)


class Chapter06(Chapter01):
    prefix = "6_"
    timeline_name = "chapter06_timeline.json"
    chapter = staticmethod(embedding)


class Chapter07(Chapter01):
    prefix = "7_"
    timeline_name = "chapter07_timeline.json"
    chapter = staticmethod(special)


