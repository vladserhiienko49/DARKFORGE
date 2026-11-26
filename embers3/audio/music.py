"""Original quiet dark-fantasy score (A minor / Dorian colour) for the Embers of the Spire story reel.
MIDI via mido, rendered with FluidSynth + FluidR3_GM. 60 BPM -> 1 beat = 1 s."""
import os, subprocess
import numpy as np
import mido

HERE = os.path.dirname(os.path.abspath(__file__))
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPB = 480
rng = np.random.default_rng(11)
N = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def nn(s): return 12 * (int(s[-1]) + 1) + N[s[:-1]]
events = []
def note(ch, t, dur, p, vel):
    p = nn(p) if isinstance(p, str) else p
    t = max(0, t + rng.normal(0, 0.01))
    events.append((t, ch, "on", p, int(np.clip(vel + rng.normal(0, 2), 1, 127))))
    events.append((t + dur, ch, "off", p, 0))
def cc(ch, t, num, val): events.append((t, ch, "cc", num, int(np.clip(val, 0, 127))))
def ramp(ch, t0, t1, num, v0, v1, steps=24):
    for i in range(steps + 1):
        k = i / steps; cc(ch, t0 + (t1 - t0) * k, num, v0 + (v1 - v0) * k)

HARP, STR, PAD, CHOIR, CELLO, PIANO = 0, 1, 2, 3, 4, 5
PROGRAMS = {HARP: 46, STR: 48, PAD: 89, CHOIR: 52, CELLO: 42, PIANO: 0}
END = 118.0
# chords every 4 s: Am - F - C/G - Em - Am - F - Dm - E(sus) ... then resolve
CH = [("A1", ["E3", "A3", "C4", "E4"]), ("F1", ["C3", "A3", "C4", "F4"]), ("C2", ["G3", "C4", "E4", "G4"]),
      ("E1", ["B2", "E3", "G3", "B3"]), ("A1", ["E3", "A3", "C4", "E4"]), ("F1", ["C3", "A3", "C4", "F4"]),
      ("D2", ["A3", "D4", "F4", "A4"]), ("E1", ["B2", "E3", "G#3", "B3"]), ("A1", ["E3", "A3", "C4", "E4"]),
      ("F1", ["C3", "A3", "C4", "F4"]), ("D2", ["A3", "D4", "F4", "A4"]), ("E1", ["B2", "E3", "G#3", "B3"]),
      ("A1", ["E3", "A3", "C4", "E4"]), ("A1", ["A2", "E3", "A3", "C4"]), ("A1", ["A2", "E3", "A3"])]
CH = [CH[i % 15] for i in range(29)]
for i, (bass, v) in enumerate(CH):
    t = i * 4.0
    d = 4.4
    grow = min(1.0, 0.35 + t / 40.0)
    for p in v:
        note(PAD, t, d, p, 40 * grow + 8)
    note(CELLO, t, d, bass, 46 * grow + 6)
    if t >= 8:
        for p in v[1:]:
            note(STR, t, d, p, 34 * grow + 10)
    # sparse harp arpeggio (very quiet, old music-box feel)
    pat = [v[0], v[1], v[2], v[-1], v[2], v[1]]
    for k, p in enumerate(pat):
        note(HARP, t + 0.5 + k * 0.62, 1.6, p, 26 + 6 * grow)
ramp(PAD, 0, 4, 7, 0, 90); ramp(PAD, 106, 116, 7, 90, 0)
ramp(STR, 7, 14, 7, 0, 80); ramp(STR, 40, 50, 7, 80, 95); ramp(STR, 104, 116, 7, 95, 0)
ramp(CELLO, 0, 5, 7, 0, 85); ramp(CELLO, 106, 116, 7, 85, 0)
# choir enters ~20 s, swells to the end
for i in range(5, 27):
    t = i * 4.0; v = CH[i][1]
    for p in v[:3]:
        note(CHOIR, t, 4.4, p, 36 + 2 * (i - 5))
ramp(CHOIR, 19, 26, 7, 0, 60); ramp(CHOIR, 36, 60, 7, 60, 85); ramp(CHOIR, 60, 90, 7, 85, 100); ramp(CHOIR, 104, 116, 7, 100, 0)
# lonely piano melody (the old man's memory)
MEL = [(5.0, "E5", 2.0), (7.5, "C5", 1.5), (9.0, "D5", 2.5), (13.0, "E5", 1.5), (14.5, "G5", 2.0), (17.0, "A5", 3.0),
       (21.0, "G5", 1.5), (22.5, "E5", 2.0), (25.0, "F5", 2.5), (29.0, "E5", 1.5), (30.5, "D5", 1.5), (32.0, "C5", 3.0),
       (37.0, "E5", 1.5), (38.5, "A5", 2.0), (41.0, "B5", 3.5), (46.0, "A5", 3.0), (50.0, "E5", 4.0)]
for off in (0, 56):
    for t, p, d in MEL:
        note(PIANO, t + off, d, p, 44)
# final low pedal
note(CELLO, 106.0, 8.0, "A1", 55); note(PAD, 106.0, 8.0, "A2", 50)

def write(path):
    mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1_000_000, time=0))
    msgs = []
    pan = {HARP: 80, STR: 50, PAD: 70, CHOIR: 64, CELLO: 56, PIANO: 60}
    for ch, prog in PROGRAMS.items():
        msgs += [(0.0, mido.Message("program_change", channel=ch, program=prog)),
                 (0.0, mido.Message("control_change", channel=ch, control=91, value=100)),
                 (0.0, mido.Message("control_change", channel=ch, control=10, value=pan[ch])),
                 (0.0, mido.Message("control_change", channel=ch, control=7, value=0 if ch in (STR, CHOIR, PAD, CELLO) else 100))]
    for t, ch, typ, a, b in events:
        if typ == "on": msgs.append((t, mido.Message("note_on", channel=ch, note=a, velocity=b)))
        elif typ == "off": msgs.append((t, mido.Message("note_off", channel=ch, note=a, velocity=0)))
        else: msgs.append((t, mido.Message("control_change", channel=ch, control=a, value=b)))
    msgs.sort(key=lambda m: (m[0], 0 if m[1].type != "note_on" else 1))
    last = 0
    for t, m in msgs:
        m.time = max(0, int(round((t - last) * TPB))); tr.append(m); last += m.time / TPB
    tr.append(mido.MetaMessage("end_of_track", time=TPB * 2)); mid.save(path)

if __name__ == "__main__":
    mp, wav = os.path.join(HERE, "music.mid"), os.path.join(HERE, "music_raw.wav")
    write(mp)
    subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-o", "synth.reverb.room-size=0.9",
                    "-o", "synth.reverb.level=0.8", "-F", wav, SF2, mp], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("ok", wav)
