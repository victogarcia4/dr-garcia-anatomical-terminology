"""Build the timed English master and study audio. KOKORO_DIR contains Kokoro v1 weights."""

from pathlib import Path
import os
import json
import numpy as np
import soundfile as sf
import subprocess
import imageio_ffmpeg
import hashlib
from kokoro_onnx import Kokoro

os.chdir(Path(__file__).resolve().parent)
Path("cache").mkdir(exist_ok=True)
model = Path(os.environ["KOKORO_DIR"])
import onnxruntime as rt

opt = rt.SessionOptions()
opt.intra_op_num_threads = 3
k = Kokoro.from_session(
    rt.InferenceSession(str(model / "kokoro-v1.0.onnx"), sess_options=opt),
    str(model / "voices-v1.0.bin"),
)
voice = "af_heart"
assert voice in k.get_voices()
lesson = json.loads(Path("lesson.json").read_text("utf8"))
scenes = [[a[0], a[1], a[4:]] for a in lesson["scenes"]]
experiments = [x[3] for x in lesson["cases"]]


def speak(s):
    for a in ["DNA", "RNA", "ATP"]:
        s = s.replace(a, " ".join(a))
    file = Path(
        "cache/" + hashlib.sha256((voice + s).encode()).hexdigest()[:14] + ".wav"
    )
    if not file.exists():
        x, sr = k.create(s, voice=voice, lang="en-us", speed=1.02)
        assert sr == 24000
        x = x / max(0.01, np.max(abs(x))) * 0.83
        sf.write(file, x, sr)
    return sf.read(file, dtype="float32")[0]


def stamp(t):
    ms = round(t * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


parts = []
cues = []
chapters = []
n = 0


def add(x):
    global n
    parts.append(x)
    n += len(x)


def delay(t):
    add(np.zeros(int(24000 * t), np.float32))


for i, (title, loc, lines) in enumerate(scenes):
    chapter = dict(title=title, loc=loc, start=n / 24000, lines=[])
    delay(0.65 if i else 1)
    for s in lines:
        start = n / 24000
        x = speak(s)
        add(x)
        end = n / 24000
        print(round(start, 2), round(end - start, 1), s, flush=True)
        chapter["lines"].append([start, end, s])
        import textwrap

        chunks = textwrap.wrap(s, 39, break_long_words=False)
        if len(chunks) > 2:
            j = min(
                range(1, len(s)),
                key=lambda j: abs(j - len(s) / 2) if s[j] == " " else 999,
            )
            chunks = [s[:j], s[j + 1 :]]
        else:
            chunks = [s]
        t = start
        for ix, a in enumerate(chunks):
            stop = (
                end + 0.14
                if ix == len(chunks) - 1
                else start + (end - start) * len(a) / len(s)
            )
            if len(a) > 41:
                mid = min(
                    [j for j, c in enumerate(a) if c == " "],
                    key=lambda j: abs(j - len(a) / 2),
                )
                a = a[:mid] + "\n" + a[mid + 1 :]
            cues.append(f"{stamp(t)} --> {stamp(stop)}\n" + a)
            t = stop
        delay(0.38)
    delay(0.52)
    chapter["end"] = n / 24000
    chapters.append(chapter)
delay(4)
sf.write("cache/voice.wav", np.concatenate(parts), 24000)
Path("cache/scenes.json").write_text(json.dumps(chapters, indent=2))
Path("../app/data.js").write_text(
    "const chapters="
    + json.dumps(chapters)
    + ";\nconst cases="
    + json.dumps(experiments)
    + ";\n"
)
Path("../app/media/English.vtt").write_text(
    "WEBVTT\n\n" + "\n\n".join(cues) + "\n", encoding="utf8"
)
for i, s in enumerate(experiments):
    x = np.concatenate(
        [np.r_[speak(a + "."), np.zeros(9000)] for a in s[:-1].split(". ")]
    )
    sf.write(f"cache/case{i}.wav", x, 24000)
    subprocess.run(
        [
            imageio_ffmpeg.get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-i",
            f"cache/case{i}.wav",
            f"../app/media/case{i}.mp3",
        ],
        check=True,
    )
