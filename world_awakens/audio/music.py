"""Original score for DARKFORGE - THE WORLD AWAKENS.
Composed as MIDI (mido) and rendered with FluidSynth + FluidR3_GM (MIT licensed soundfont).
60 BPM -> 1 beat = 1 second, so all times below are in seconds."""
import os, subprocess
import numpy as np
import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPB = 480
rng = np.random.default_rng(7)

N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def nn(s):
    name, octv = s[:-1], int(s[-1])
    return 12 * (octv + 1) + N[name]

events = []   # (time_s, channel, type, a, b)
def note(ch, t, dur, pitch, vel):
    if isinstance(pitch, str):
        pitch = nn(pitch)
    t += rng.normal(0, 0.008)
    events.append((max(0, t), ch, "on", pitch, int(np.clip(vel + rng.normal(0, 3), 1, 127))))
    events.append((max(0, t) + dur, ch, "off", pitch, 0))

def cc(ch, t, num, val):
    events.append((t, ch, "cc", num, int(np.clip(val, 0, 127))))

def ramp(ch, t0, t1, num, v0, v1, steps=24):
    for i in range(steps + 1):
        k = i / steps
        cc(ch, t0 + (t1 - t0) * k, num, v0 + (v1 - v0) * k)

# channels / programs (GM, 0-based)
PIANO, STR, PAD, CHOIR, CELESTA, HORN, CELLO, BASSPAD = 0, 1, 2, 3, 4, 5, 6, 7
PROGRAMS = {PIANO: 0, STR: 49, PAD: 89, CHOIR: 52, CELESTA: 8, HORN: 60, CELLO: 42, BASSPAD: 95}

CHORDS = [  # time, bass, voicing (dreamy D major with lydian colour)
    (0.0, "D2", ["A3", "D4", "E4", "F#4"]),
    (3.0, "B1", ["F#3", "A3", "D4", "F#4"]),
    (6.0, "G1", ["D3", "F#3", "B3", "D4"]),
    (9.0, "A1", ["E3", "A3", "D4", "E4"]),
    (12.0, "F#2", ["A3", "D4", "F#4", "A4"]),
    (15.0, "G1", ["D3", "F#3", "B3", "E4"]),
    (18.0, "E2", ["G3", "B3", "D4", "F#4"]),
    (21.0, "A1", ["E3", "A3", "C#4", "E4"]),
    (24.0, "B1", ["F#3", "A3", "D4", "F#4"]),
    (27.0, "G1", ["D3", "F#3", "B3", "C#4"]),
    (30.0, "D2", ["A3", "C#4", "E4", "F#4"]),
]

def arpeggio(t0, dur, bass, voicing, vel):
    pat = [bass] + voicing + [voicing[-1][:-1] + str(int(voicing[-1][-1]) + 1)] + voicing[::-1][1:3]
    step = 0.375
    n = int(dur / step)
    for i in range(n):
        p = pat[i % len(pat)]
        if i % len(pat) == 0 and i > 0:
            p = bass if rng.random() < 0.7 else voicing[0]
        v = vel * (1.0 if i % 4 == 0 else 0.82)
        note(PIANO, t0 + i * step, 1.6, p, v)

# -------- piano bed 0 .. 30 s
for i, (t, b, v) in enumerate(CHORDS[:-1]):
    vel = 38 if t < 12 else (44 if t < 22 else 50)
    arpeggio(t, 3.0, b, v, vel)
# -------- melody (piano, upper) from 12 s
MEL = [(12.0, "F#5", 1.5), (13.5, "E5", 0.75), (14.25, "D5", 0.75), (15.0, "B4", 1.5), (16.5, "D5", 1.5),
       (18.0, "F#5", 1.0), (19.0, "G5", 0.5), (19.5, "F#5", 0.5), (20.0, "E5", 1.0), (21.0, "C#5", 2.0),
       (24.0, "D5", 1.0), (25.0, "F#5", 1.0), (26.0, "A5", 1.0), (27.0, "G#5", 1.5), (28.5, "F#5", 1.5)]
for t, p, d in MEL:
    note(PIANO, t, d * 1.3, p, 56)
# -------- warm pad 0 .. 36
for t, b, v in CHORDS:
    d = 3.2 if t < 30 else 6.5
    for p in v[:3]:
        note(PAD, t, d, p, 46)
ramp(PAD, 0, 2.5, 7, 0, 92)
ramp(PAD, 30.0, 36.0, 7, 92, 10)
# -------- strings 11 .. 31
for t, b, v in CHORDS[4:]:
    d = 3.1 if t < 30 else 4.0
    note(STR, t, d, b if isinstance(b, str) else b, 50)
    for p in v:
        note(STR, t, d, p, 52)
ramp(STR, 11.0, 14.0, 7, 0, 70)
ramp(STR, 22.0, 26.0, 7, 70, 100)
ramp(STR, 29.0, 33.0, 7, 100, 0)
note(CELLO, 12.0, 6.0, "D3", 50); note(CELLO, 18.0, 3.0, "E3", 50); note(CELLO, 21.0, 3.0, "A2", 52)
note(CELLO, 24.0, 3.0, "B2", 55); note(CELLO, 27.0, 3.2, "G2", 55)
ramp(CELLO, 11.0, 14.0, 7, 0, 75); ramp(CELLO, 29.0, 32.0, 7, 75, 0)
# -------- choir + horn swell 22 .. 31
for t, b, v in CHORDS[7:10]:
    for p in v[1:]:
        note(CHOIR, t, 3.1, p, 48)
ramp(CHOIR, 21.5, 24.0, 7, 0, 85); ramp(CHOIR, 28.5, 31.0, 7, 85, 0)
note(HORN, 24.0, 3.0, "F#3", 40); note(HORN, 27.0, 3.0, "D3", 40)
ramp(HORN, 23.5, 25.0, 7, 0, 70); ramp(HORN, 29.0, 30.5, 7, 70, 0)
# -------- celesta sparkles on title reveals
for t in (0.9, 6.9, 12.4, 13.7, 15.0, 22.2, 25.2, 28.4):
    for k, p in enumerate(["A5", "D6", "F#6", "A6"]):
        note(CELESTA, t + k * 0.09, 1.2, p, 34 - k * 3)
# -------- thinning: sparse piano after 30 s (music almost disappears)
for t, p, v in ((30.0, "D3", 40), (31.6, "A4", 30), (33.3, "F#4", 26), (35.6, "D4", 22)):
    note(PIANO, t, 3.0, p, v)
# -------- after the eye: dark title chord (D minor colour)
for p, v in (("D1", 48), ("D2", 44), ("A2", 34)):
    note(PIANO, 40.6, 4.0, p, v)
for p in ("D3", "F3", "A3", "E4"):
    note(CHOIR, 40.6, 3.9, p, 44)
ramp(CHOIR, 40.4, 41.4, 7, 0, 70); ramp(CHOIR, 43.4, 44.4, 7, 70, 0)
note(BASSPAD, 40.6, 3.9, "D2", 50)
ramp(BASSPAD, 40.5, 41.5, 7, 0, 80); ramp(BASSPAD, 43.5, 44.4, 7, 80, 0)
# final little motif
for t, p in ((42.4, "A4"), (42.9, "F4"), (43.4, "D5")):
    note(PIANO, t, 1.6, p, 30)

def write_mid(path):
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    msgs = []
    for ch, prog in PROGRAMS.items():
        msgs.append((0.0, mido.Message("program_change", channel=ch, program=prog)))
        msgs.append((0.0, mido.Message("control_change", channel=ch, control=91, value=90)))   # reverb send
        msgs.append((0.0, mido.Message("control_change", channel=ch, control=93, value=30)))   # chorus
        if ch in (STR, CHOIR, CELLO, HORN, BASSPAD):
            msgs.append((0.0, mido.Message("control_change", channel=ch, control=7, value=0)))
        else:
            msgs.append((0.0, mido.Message("control_change", channel=ch, control=7, value=100)))
    pan = {PIANO: 64, STR: 50, PAD: 78, CHOIR: 70, CELESTA: 90, HORN: 40, CELLO: 56, BASSPAD: 64}
    for ch, p in pan.items():
        msgs.append((0.0, mido.Message("control_change", channel=ch, control=10, value=p)))
    msgs.append((0.0, mido.Message("control_change", channel=PIANO, control=64, value=0)))
    for t, ch, typ, a, b in events:
        if typ == "on":
            msgs.append((t, mido.Message("note_on", channel=ch, note=a, velocity=b)))
        elif typ == "off":
            msgs.append((t, mido.Message("note_off", channel=ch, note=a, velocity=0)))
        else:
            msgs.append((t, mido.Message("control_change", channel=ch, control=a, value=b)))
    msgs.sort(key=lambda m: (m[0], 0 if m[1].type != "note_on" else 1))
    last = 0
    for t, m in msgs:
        dt = int(round((t - last) * TPB))
        m.time = max(0, dt)
        tr.append(m)
        last = last + m.time / TPB
    tr.append(mido.MetaMessage("end_of_track", time=TPB * 2))
    mid.save(path)

if __name__ == "__main__":
    mp = os.path.join(HERE, "music.mid")
    wav = os.path.join(HERE, "music_raw.wav")
    write_mid(mp)
    subprocess.run(["fluidsynth", "-ni", "-g", "0.55", "-r", "48000", "-o", "synth.reverb.room-size=0.85",
                    "-o", "synth.reverb.width=0.9", "-o", "synth.reverb.level=0.7", "-F", wav, SF2, mp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("music written", wav)
