import os, sys, subprocess, time
import multiprocessing as mp
import scenes
from lib import W, H, FPS
OUT = sys.argv[1]
N = int(scenes.DUR * FPS)
if __name__ == "__main__":
    scenes.setup()
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                           "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    ctx = mp.get_context("fork")
    t0 = time.time()
    with ctx.Pool(4) as pool:
        for i, f in enumerate(pool.imap(scenes.frame, range(N), chunksize=2)):
            ff.stdin.write(f.tobytes())
            if i % 60 == 0:
                print(i, round(time.time() - t0), flush=True)
    ff.stdin.close(); ff.wait()
    print("done", round(time.time() - t0))
