import direct as d
from studio import *
import threading, queue


def render(n):
    d.setup(n)
    root = d.root
    p = root / "production"
    out = p / "cache/clean.mp4"
    proc = subprocess.Popen(
        [
            get_ffmpeg_exe(),
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgba",
            "-s",
            "1920x1080",
            "-r",
            "24",
            "-i",
            "-",
            "-vf",
            "vflip,format=yuv420p",
            "-threads",
            "6",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-g",
            "48",
            out,
        ],
        stdin=subprocess.PIPE,
    )
    q = queue.Queue(4)

    def send():
        while True:
            frame = q.get()
            if frame is None:
                break
            proc.stdin.write(frame)
        proc.stdin.close()

    worker = threading.Thread(target=send, daemon=True)
    worker.start()
    idx = 0
    clock = time.monotonic()
    prev = None
    for i, c in enumerate(d.sc):
        print(
            i,
            c["title"],
            idx,
            "frames",
            round(time.monotonic() - clock, 1),
            "s",
            flush=True,
        )
        for j, (st, en, _) in enumerate(c["lines"]):
            begin = c["start"] if j == 0 else st - 0.16
            stop = c["end"] if j + 1 == len(c["lines"]) else c["lines"][j + 1][0] - 0.16
            first = idx
            for k in range(first, round(stop * 24)):
                now = k / 24
                t = now - c["start"]
                u = clamp((now - begin) / (stop - begin))
                progress = t / (c["end"] - c["start"])
                frame = d.frame(i, j, t, u, progress)
                if k - first < 7 and prev:
                    frame = Image.blend(
                        Image.frombytes("RGBA", (1920, 1080), prev),
                        Image.frombytes("RGBA", (1920, 1080), frame),
                        ease((k - first + 1) / 8),
                    ).tobytes()
                if j == 1 and k == round((st + en) * 12):
                    pic = (
                        Image.frombytes("RGBA", (1920, 1080), frame)
                        .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                        .convert("RGB")
                    )
                    pic.resize((1280, 720), Image.Resampling.LANCZOS).save(
                        root
                        / "app/media"
                        / ("cover.jpg" if i == 0 else str(i) + ".jpg"),
                        quality=95,
                    )
                q.put(frame)
                idx += 1
            prev = frame
    print("Credits", idx, round(time.monotonic() - clock, 1), flush=True)
    credit = d.frame(len(d.sc), 0, 0, 0, 0)
    for k in range(96):
        q.put(credit)
    q.put(None)
    worker.join()
    if proc.wait():
        raise RuntimeError("encode failed")
    subprocess.run([sys.executable, "-X", "utf8", p / "package.py"], check=True)
    print("complete", n, round(time.monotonic() - clock, 1), flush=True)


if __name__ == "__main__":
    render(3)
