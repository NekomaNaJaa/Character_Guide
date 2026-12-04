import subprocess
from pathlib import Path

OUT_DIR = Path(r"d:\Story Plan\customix-house-metaphor\assets\audio")

def make_sfx():
    specs = [
        ("sfx_boom_sparkle.mp3", ["sine=f=523.25:d=0.16", "sine=f=659.25:d=0.16", "sine=f=783.99:d=0.35"],
         "[0:a][1:a][2:a]concat=n=3:v=0:a=1,afade=t=out:st=0.40:d=0.27,volume=0.35"),
        ("sfx_whoosh.mp3", ["anoisesrc=d=0.45:c=pink:r=44100"],
         "[0:a]bandpass=f=700:width_type=h:w=500,afade=t=in:st=0:d=0.12,afade=t=out:st=0.22:d=0.23,volume=0.48"),
        ("sfx_crack_alert.mp3", ["sine=f=190:d=0.38"],
         "[0:a]vibrato=f=18:d=0.6,afade=t=out:st=0.15:d=0.23,volume=0.42"),
        ("sfx_wrench.mp3", ["sine=f=440:d=0.12", "sine=f=587.33:d=0.22"],
         "[0:a][1:a]concat=n=2:v=0:a=1,afade=t=out:st=0.18:d=0.16,volume=0.35"),
        ("sfx_cta_chime.mp3", ["sine=f=523.25:d=0.18", "sine=f=783.99:d=0.18", "sine=f=1046.5:d=0.42"],
         "[0:a][1:a][2:a]concat=n=3:v=0:a=1,afade=t=out:st=0.45:d=0.33,volume=0.32"),
    ]
    for fname, inputs, fc in specs:
        cmd = ["ffmpeg", "-y"]
        for src in inputs:
            cmd += ["-f", "lavfi", "-i", src]
        cmd += ["-filter_complex", fc, "-ar", "44100", "-ac", "2", str(OUT_DIR / fname)]
        subprocess.run(cmd, capture_output=True, check=True)
        print(f"SFX {fname}")


def make_bgm():
    acts = [
        ("bgm_act1.mp3", "sine=f=261.63:d=15.5", "sine=f=329.63:d=15.5",
         "[0:a][1:a]amix=inputs=2:duration=shortest,tremolo=f=2.0:d=0.35,lowpass=f=650,afade=t=in:st=0:d=0.5,afade=t=out:st=14.5:d=1.0,volume=0.065"),
        ("bgm_act2.mp3", "sine=f=146.83:d=8.0", "sine=f=174.61:d=8.0",
         "[0:a][1:a]amix=inputs=2:duration=shortest,tremolo=f=3.0:d=0.45,lowpass=f=480,afade=t=in:st=0:d=0.3,afade=t=out:st=7.0:d=1.0,volume=0.075"),
        ("bgm_act3.mp3", "sine=f=293.66:d=27.0", "sine=f=440.00:d=27.0",
         "[0:a][1:a]amix=inputs=2:duration=shortest,tremolo=f=2.2:d=0.3,lowpass=f=720,afade=t=in:st=0:d=0.5,afade=t=out:st=25.5:d=1.5,volume=0.07"),
    ]
    for fname, s1, s2, fc in acts:
        subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", s1, "-f", "lavfi", "-i", s2,
             "-filter_complex", fc, "-ar", "44100", "-ac", "2", str(OUT_DIR / fname)],
            capture_output=True, check=True
        )
        print(f"BGM {fname}")


if __name__ == "__main__":
    make_sfx()
    make_bgm()
