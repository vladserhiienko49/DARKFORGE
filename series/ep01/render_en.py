import sys, subprocess, time, os
sys.path.insert(0, '/home/user/DARKFORGE/series/ep01')
import numpy as np
import story_en as story
FPS = 30
def run(a, b, out):
    story.S()
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.2', out], stdin=subprocess.PIPE)
    t0 = time.time()
    for f in range(a, b):
        fr = story.frame_final(f / FPS)
        p.stdin.write(np.ascontiguousarray(fr).tobytes())
        if (f - a) % 60 == 0: print(f'{out} {f - a}/{b - a} {time.time() - t0:.0f}s', flush=True)
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    run(a, b, out)
