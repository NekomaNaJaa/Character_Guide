import argparse
import json
import math
import os
import re
import struct
import subprocess
import wave
from pathlib import Path

P = Path(r"d:\Story Plan\cx-customix-ep1\work\episode1-hyperframes")
B = Path(r"d:\Story Plan\cx-customix-ep1\work\audio-build")
SCRATCH = Path(r"C:\Users\Lenovo\.gemini\antigravity\brain\f53967c6-b3fc-4f6b-a383-c2cb81778d03\scratch")
ENV_PATH = Path(r"D:\Story Plan\.env")

TOTAL_DUR = 68.640
SR = 48000

SHIFT_RULES = [
    (0.0,    9.333,  0.000),
    (9.333,  18.458, 0.700),
    (18.458, 30.542, 1.400),
    (30.542, 37.042, None),   # discard old scene-4
    (37.042, 42.917, 4.648),
    (42.917, 48.792, 5.348),
    (48.792, 999.0,  None),   # discard ending
]

SCENE_BOUNDARIES = [5.75, 9.333, 18.458, 30.542, 37.042, 42.917, 48.792]

FALLBACK_A_WINDOWS = [
    (0.58,  5.07,  0.000),   # Scene 0 (0.83-0.25 .. 4.82+0.25)
    (5.75,  9.40,  0.000),   # Scene 1 (speech ends 9.31; <9.45 pause check)
    (10.04, 18.54, 0.700),   # Scene 2 (speech ends 18.46; +0.700 = 19.24 < 19.25 pause check)
    (19.15, 30.79, 1.400),   # Scene 3 (19.405-0.25 .. 30.542+0.25)
    (37.73, 43.17, 4.648),   # Scene 5 (37.985-0.25 .. 42.917+0.25 -> ends 47.818 < 47.95 pause check)
    (43.60, 48.74, 5.348),   # Scene 6 (43.855-0.25 .. 48.485+0.25 -> ends 54.088 < 54.740 hard cut)
]


def load_api_key() -> str:
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("ELEVENLABS_API_KEY="):
            return s.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("ELEVENLABS_API_KEY missing in .env")


def probe_dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


def measure_mean_db(path: Path, ss: float = None, to: float = None) -> float:
    cmd = ["ffmpeg", "-v", "info"]
    if ss is not None:
        cmd += ["-ss", f"{ss:.4f}"]
    if to is not None:
        cmd += ["-to", f"{to:.4f}"]
    cmd += ["-i", str(path), "-af", "volumedetect", "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", res.stderr)
    if not m:
        raise RuntimeError(f"volumedetect failed on {path}: {res.stderr[-300:]}")
    return float(m.group(1))


def detect_silences(path: Path, noise_db: int, min_dur: float):
    res = subprocess.run(
        ["ffmpeg", "-i", str(path),
         "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}",
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    silences = []
    cur_start = None
    for line in res.stderr.splitlines():
        ms = re.search(r"silence_start:\s*([\d.]+)", line)
        if ms:
            cur_start = float(ms.group(1))
        me = re.search(r"silence_end:\s*([\d.]+)", line)
        if me:
            end_t = float(me.group(1))
            st_t = cur_start if cur_start is not None else 0.0
            silences.append((st_t, end_t))
            cur_start = None
    dur = probe_dur(path)
    if cur_start is not None:
        silences.append((cur_start, dur))
    return silences, dur


def complement_intervals(silences, total_dur: float, min_speech: float = 0.04):
    intervals = []
    pos = 0.0
    for s_start, s_end in silences:
        if s_start - pos >= min_speech:
            intervals.append((pos, s_start))
        pos = max(pos, s_end)
    if total_dur - pos >= min_speech:
        intervals.append((pos, total_dur))
    return intervals


def lookup_shift(t: float):
    for a, b, off in SHIFT_RULES:
        if a <= t < b:
            return off
    return None


def step_isolate():
    B.mkdir(parents=True, exist_ok=True)
    orig_m4a = P / "assets" / "audio_orig.m4a"
    orig_wav = B / "orig_0_48.wav"
    vo_iso = B / "vo_iso.mp3"
    flag = B / "fallback_a.flag"
    if flag.exists():
        flag.unlink()

    subprocess.run([
        "ffmpeg", "-y", "-i", str(orig_m4a),
        "-t", "48.792", "-ar", str(SR), "-ac", "2", str(orig_wav)
    ], check=True, capture_output=True)

    api_key = load_api_key()
    res = subprocess.run([
        "curl.exe", "-s", "-X", "POST",
        "-H", f"xi-api-key: {api_key}",
        "-F", f"audio=@{orig_wav}",
        "-o", str(vo_iso),
        "-w", "%{http_code}",
        "https://api.elevenlabs.io/v1/audio-isolation",
    ], capture_output=True, text=True)

    http_code = res.stdout.strip()
    size = vo_iso.stat().st_size if vo_iso.exists() else 0
    print(f"Audio isolation HTTP={http_code}, size={size} bytes")
    if res.returncode != 0 or http_code != "200" or size <= 50 * 1024:
        print("WARNING: Audio isolation failed -> activating Fallback A")
        flag.write_text(f"http={http_code} size={size}\n", encoding="utf-8")
    else:
        print("Audio isolation succeeded.")


def step_build():
    B.mkdir(parents=True, exist_ok=True)
    orig_m4a = P / "assets" / "audio_orig.m4a"
    vo_iso = B / "vo_iso.mp3"
    flag = B / "fallback_a.flag"
    used_fallback_a = flag.exists() or not vo_iso.exists() or vo_iso.stat().st_size <= 50 * 1024

    seg_dir = B / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)

    # --- Step 2b: Old VO extraction & shifting ---
    placed_segs = []  # list of (path, new_start, old_s, old_e)
    if not used_fallback_a:
        silences, iso_dur = detect_silences(vo_iso, noise_db=-40, min_dur=0.18)
        speech = complement_intervals(silences, iso_dur, min_speech=0.05)

        # Verify no interval crosses a shift range boundary
        mapped = []
        print("=== Speech Interval Mapping (audio-isolation) ===")
        for i, (s, e) in enumerate(speech):
            # Ignore stray bleed from scene-0 into scene-1 or scene boundaries? Check strictly first!
            off_s = lookup_shift(s)
            off_e = lookup_shift(max(s, e - 0.001))
            if off_s != off_e:
                raise AssertionError(f"REPLAN: Speech interval [{s:.3f}, {e:.3f}] crosses shift range boundary! off_s={off_s}, off_e={off_e}")
            if off_s is None:
                print(f"  DROP [{s:.3f}, {e:.3f}]")
                continue
            pre = min(0.06, s)
            post = min(0.06, iso_dur - e)
            cut_s = s - pre
            cut_e = e + post
            new_s = cut_s + off_s
            new_e = cut_e + off_s
            mapped.append((cut_s, cut_e, new_s, new_e, s, e, off_s))
            print(f"  KEEP [{s:.3f}, {e:.3f}] -> shift +{off_s:.3f} -> [{new_s:.3f}, {new_e:.3f}]")

        # Assert no overlap after shifting
        for idx in range(len(mapped) - 1):
            _, _, ns1, ne1, *_ = mapped[idx]
            _, _, ns2, ne2, *_ = mapped[idx + 1]
            if ne1 > ns2:
                raise AssertionError(f"REPLAN: Shifted intervals overlap! [{ns1:.3f}, {ne1:.3f}] vs [{ns2:.3f}, {ne2:.3f}]")

        # Measure combined speech mean dB (concat raw speech intervals first)
        concat_list = seg_dir / "concat.txt"
        raw_paths = []
        for idx, (cs, ce, ns, ne, s, e, off_s) in enumerate(mapped):
            raw_p = seg_dir / f"raw_{idx:02d}.wav"
            dur = ce - cs
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{cs:.4f}", "-t", f"{dur:.4f}", "-i", str(vo_iso),
                "-af", f"afade=t=in:st=0:d=0.03,afade=t=out:st={max(0, dur - 0.03):.4f}:d=0.03",
                "-ar", str(SR), "-ac", "2", str(raw_p)
            ], check=True, capture_output=True)
            raw_paths.append(raw_p)

        concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in raw_paths), encoding="utf-8")
        iso_concat = seg_dir / "iso_speech_all.wav"
        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
            "-c", "copy", str(iso_concat)
        ], check=True, capture_output=True)
        iso_mean = measure_mean_db(iso_concat)
        iso_gain = max(-12.0, min(12.0, -19.0 - iso_mean))
        print(f"Iso speech mean={iso_mean:.2f} dB -> global gain={iso_gain:+.2f} dB")

        for idx, (cs, ce, ns, ne, s, e, off_s) in enumerate(mapped):
            g_p = seg_dir / f"seg_{idx:02d}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-i", str(raw_paths[idx]),
                "-af", f"volume={iso_gain:.2f}dB",
                "-ar", str(SR), "-ac", "2", str(g_p)
            ], check=True, capture_output=True)
            placed_segs.append((g_p, ns))
    else:
        print("=== Using Fallback A (caption cue windows from audio_orig.m4a) ===")
        for idx, (cs, ce, off_s) in enumerate(FALLBACK_A_WINDOWS):
            dur = ce - cs
            ns = cs + off_s
            p_out = seg_dir / f"fb_{idx:02d}.wav"
            subprocess.run([
                "ffmpeg", "-y", "-ss", f"{cs:.4f}", "-t", f"{dur:.4f}", "-i", str(orig_m4a),
                "-af", f"afade=t=in:st=0:d=0.08,afade=t=out:st={max(0, dur - 0.08):.4f}:d=0.08",
                "-ar", str(SR), "-ac", "2", str(p_out)
            ], check=True, capture_output=True)
            placed_segs.append((p_out, ns))
            print(f"  FALLBACK [{cs:.3f}, {ce:.3f}] -> shift +{off_s:.3f} -> [{ns:.3f}, {ns+dur:.3f}]")

    # Scene-4 GarnGluay VO
    s4_raw = SCRATCH / "s4_v3_natural.mp3"
    s4_trim = B / "s4_trim.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(s4_raw),
        "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,areverse",
        "-ar", str(SR), "-ac", "2", str(s4_trim)
    ], check=True, capture_output=True)
    L4_raw = probe_dur(s4_trim)
    s4_mean = measure_mean_db(s4_trim)
    s4_gain = max(-10.0, min(10.0, -19.1 - s4_mean))
    tempo = 1.0
    if L4_raw > 7.50:
        tempo = L4_raw / 7.50
        if tempo > 1.08:
            raise AssertionError(f"REPLAN: Scene-4 VO L4={L4_raw:.3f}s requires atempo={tempo:.3f} > 1.08")
    s4_final = B / "s4_vo_final.wav"
    af_s4 = f"atempo={tempo:.6f},volume={s4_gain:.2f}dB" if tempo > 1.0005 else f"volume={s4_gain:.2f}dB"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(s4_trim), "-af", af_s4, "-ar", str(SR), "-ac", "2", str(s4_final)
    ], check=True, capture_output=True)
    L4 = probe_dur(s4_final)
    print(f"Scene-4 VO: raw_trimmed={L4_raw:.3f}s, atempo={tempo:.4f}, gain={s4_gain:+.2f}dB, L4={L4:.3f}s, placed at 33.492s (end {33.492+L4:.3f}s)")
    placed_segs.append((s4_final, 33.492))

    # Ending GarnGluay VO
    end_ready = SCRATCH / "end_v3_ready.wav"
    end_dur = probe_dur(end_ready)
    print(f"Ending VO: dur={end_dur:.3f}s, placed at 59.500s (end {59.500+end_dur:.3f}s)")
    placed_segs.append((end_ready, 59.500))

    # Build vo_stem.wav (exact 68.640s)
    vo_stem = B / "vo_stem.wav"
    inputs = ["-f", "lavfi", "-t", f"{TOTAL_DUR:.3f}", "-i", f"anullsrc=r={SR}:cl=stereo"]
    fc_parts = []
    mix_labels = ["[0:a]"]
    for i, (seg_path, start_t) in enumerate(placed_segs, 1):
        inputs += ["-i", str(seg_path)]
        delay_ms = int(round(start_t * 1000))
        fc_parts.append(f"[{i}:a]adelay={delay_ms}|{delay_ms}[v{i}]")
        mix_labels.append(f"[v{i}]")
    fc = ";".join(fc_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0[vo]"
    subprocess.run([
        "ffmpeg", "-y", *inputs, "-filter_complex", fc, "-map", "[vo]",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", str(SR), "-ac", "2", str(vo_stem)
    ], check=True, capture_output=True)
    print(f"Built {vo_stem.name}: duration={probe_dur(vo_stem):.3f}s")

    # --- Step 2c: Scene-4 phrase times ---
    s4_sil, _ = detect_silences(s4_final, noise_db=-32, min_dur=0.07)
    raw_internal = [(s, e) for s, e in s4_sil if s >= 0.08 and e <= L4 - 0.12]
    # Merge silences split by < 0.08s aspirated consonant blips into true phrase breaks
    internal_sil = []
    for s, e in raw_internal:
        if internal_sil and (s - internal_sil[-1][1]) < 0.08:
            ps, _ = internal_sil[-1][:2]
            internal_sil[-1] = (ps, e, e - ps)
        else:
            internal_sil.append((s, e, e - s))
    print(f"Scene-4 merged internal silences (-32dB, >=0.07s): {[(round(s,3), round(e,3), round(d,3)) for s,e,d in internal_sil]}")
    if len(internal_sil) >= 3:
        top3 = sorted(sorted(internal_sil, key=lambda x: x[2], reverse=True)[:3], key=lambda x: x[0])
        P2, P3, P4 = top3[0][1], top3[1][1], top3[2][1]
    else:
        scale = L4 / 7.5
        P2, P3, P4 = 1.60 * scale, 3.45 * scale, 5.85 * scale
        print("  Fewer than 3 internal silences -> using scaled defaults")
    if not (0 < P2 < P3 < P4 < L4):
        raise AssertionError(f"REPLAN: Unordered/out-of-range phrase times P2={P2:.3f}, P3={P3:.3f}, P4={P4:.3f}, L4={L4:.3f}")
    print(f"PHRASE_TIMES: P2={P2:.3f}, P3={P3:.3f}, P4={P4:.3f}, L4={L4:.3f}")

    # Derived scene-4 action times
    V0 = 0.85
    T_TAP = V0 + P2 + 0.55
    T_ORDER = V0 + P3
    T_PACK = V0 + P4
    print(f"SCENE4_BEATS: V0={V0:.3f}, T_TAP={T_TAP:.3f}, T_ORDER={T_ORDER:.3f}, T_PACK={T_PACK:.3f}")

    # --- Step 2d: Mouth envelope ---
    with wave.open(str(vo_stem), "rb") as wf:
        assert wf.getframerate() == SR and wf.getnchannels() == 2 and wf.getsampwidth() == 2
        n_frames = wf.getnframes()
        raw_bytes = wf.readframes(n_frames)
    samples = struct.unpack(f"<{n_frames * 2}h", raw_bytes)
    video_mouth = []
    for f_idx in range(2060):
        i0 = min(n_frames, int(round(f_idx * SR / 30.0)))
        i1 = min(n_frames, int(round((f_idx + 1) * SR / 30.0)))
        if i1 <= i0:
            video_mouth.append(0)
            continue
        sq = 0.0
        count = (i1 - i0) * 2
        for j in range(i0 * 2, i1 * 2):
            v = samples[j] / 32768.0
            sq += v * v
        rms = math.sqrt(sq / count)
        db = 20.0 * math.log10(rms) if rms > 1e-9 else -120.0
        if db < -42.0:
            lvl = 0
        elif db < -32.0:
            lvl = 1
        elif db < -24.0:
            lvl = 2
        else:
            lvl = 3
        video_mouth.append(lvl)

    mouth_js_path = P / "assets" / "mouth-data.js"
    old_text = mouth_js_path.read_text(encoding="utf-8")
    m_obj = json.loads(re.sub(r"^window\.EP1_MOUTH\s*=\s*", "", old_text).rstrip(";\r\n "))
    new_mouth = {
        "story": m_obj["story"],
        "goodbye": m_obj["goodbye"],
        "video": video_mouth,
        "fps": 30,
    }
    mouth_js_path.write_text("window.EP1_MOUTH = " + json.dumps(new_mouth) + ";\n", encoding="utf-8")
    print(f"Updated mouth-data.js with {len(video_mouth)} video frames.")

    # --- Step 2e: BGM ---
    bgm_act1 = P / "assets" / "bgm" / "bgm_act1.mp3"
    bgm_act3 = P / "assets" / "bgm" / "bgm_act3.mp3"
    bgm_raw = B / "bgm_raw.wav"
    bgm_ducked = B / "bgm_ducked.wav"

    # Loop act1 x4 with acrossfade d=0.5 (total 62.5s), trim to 55.24s, fade in 0.3s;
    # Act3 runs 54.24..68.64 (14.40s), acrossfade d=1.0 -> exact 68.640s, fade out 2.0s ending at 68.64
    fc_bgm = (
        "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=4[a1][a2][a3][a4];"
        "[a1][a2]acrossfade=d=0.5:c1=tri:c2=tri[c12];"
        "[c12][a3]acrossfade=d=0.5:c1=tri:c2=tri[c123];"
        "[c123][a4]acrossfade=d=0.5:c1=tri:c2=tri,atrim=0:55.24,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.3[act1];"
        "[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:14.40,asetpts=PTS-STARTPTS[act3];"
        "[act1][act3]acrossfade=d=1.0:c1=tri:c2=tri,afade=t=out:st=66.64:d=2.0[bgm]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", str(bgm_act1), "-i", str(bgm_act3),
        "-filter_complex", fc_bgm, "-map", "[bgm]",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", str(SR), "-ac", "2", str(bgm_raw)
    ], check=True, capture_output=True)

    bgm_mean = measure_mean_db(bgm_raw, ss=1.0, to=65.0)
    bgm_gain = -27.0 - bgm_mean
    bgm_leveled = B / "bgm_leveled.wav"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(bgm_raw),
        "-af", f"volume={bgm_gain:.2f}dB",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", str(SR), "-ac", "2", str(bgm_leveled)
    ], check=True, capture_output=True)
    print(f"BGM pre-duck mean={bgm_mean:.2f} dB -> gained {bgm_gain:+.2f} dB to ~ -27.0 dB")

    # Sidechain compress BGM keyed by vo_stem
    subprocess.run([
        "ffmpeg", "-y", "-i", str(bgm_leveled), "-i", str(vo_stem),
        "-filter_complex", "[0:a][1:a]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[duck]",
        "-map", "[duck]", "-t", f"{TOTAL_DUR:.3f}", "-ar", str(SR), "-ac", "2", str(bgm_ducked)
    ], check=True, capture_output=True)

    # --- Step 2f: SFX ---
    sfx_dir = P / "assets" / "sfx"
    sfx_events = [
        (0.74, "sfx_ding.mp3", -4),
        (1.65, "sfx_error.mp3", -12),
        (4.95, "sfx_whoosh.mp3", -6),
        (6.20, "sfx_boom_sparkle.mp3", -4),
        (9.983, "sfx_whoosh.mp3", -6),
        (19.808, "sfx_whoosh.mp3", -6),
        (21.558, "sfx_boom_sparkle.mp3", -6),
        (26.658, "sfx_error.mp3", -10),
        (32.592, "sfx_whoosh.mp3", -6),
        (32.642 + T_TAP + 0.12, "sfx_ding.mp3", -6),
        (32.642 + T_TAP + 1.06, "sfx_boom_sparkle.mp3", -6),
        (41.640, "sfx_whoosh.mp3", -6),
        (48.215, "sfx_whoosh.mp3", -6),
        (55.12, "sfx_whoosh.mp3", -6),
        (56.77, "sfx_whoosh.mp3", -4),
        (58.92, "sfx_brake_screech.mp3", -8),
        (59.500 + end_dur + 1.80, "sfx_cta_chime.mp3", -3),
    ]
    sfx_wav = B / "sfx.wav"
    s_inputs = ["-f", "lavfi", "-t", f"{TOTAL_DUR:.3f}", "-i", f"anullsrc=r={SR}:cl=stereo"]
    s_fc = []
    s_labels = ["[0:a]"]
    for i, (at_t, fname, gdb) in enumerate(sfx_events, 1):
        s_inputs += ["-i", str(sfx_dir / fname)]
        ms = int(round(at_t * 1000))
        s_fc.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={gdb}dB,adelay={ms}|{ms}[s{i}]")
        s_labels.append(f"[s{i}]")
    s_fc_str = ";".join(s_fc) + f";{''.join(s_labels)}amix=inputs={len(s_labels)}:duration=first:normalize=0[sfx]"
    subprocess.run([
        "ffmpeg", "-y", *s_inputs, "-filter_complex", s_fc_str, "-map", "[sfx]",
        "-t", f"{TOTAL_DUR:.3f}", "-ar", str(SR), "-ac", "2", str(sfx_wav)
    ], check=True, capture_output=True)

    # --- Step 2g: Final mix ---
    out_m4a = P / "assets" / "audio.m4a"
    subprocess.run([
        "ffmpeg", "-y", "-i", str(vo_stem), "-i", str(bgm_ducked), "-i", str(sfx_wav),
        "-filter_complex", "[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[out]",
        "-map", "[out]", "-t", f"{TOTAL_DUR:.3f}",
        "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), str(out_m4a)
    ], check=True, capture_output=True)

    meta = {
        "used_fallback_a": used_fallback_a,
        "L4": round(L4, 4),
        "P2": round(P2, 4),
        "P3": round(P3, 4),
        "P4": round(P4, 4),
        "V0": V0,
        "T_TAP": round(T_TAP, 4),
        "T_ORDER": round(T_ORDER, 4),
        "T_PACK": round(T_PACK, 4),
        "end_dur": round(end_dur, 4),
        "audio_m4a_dur": round(probe_dur(out_m4a), 4),
    }
    (B / "build_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("BUILD_COMPLETE:", json.dumps(meta))


def step_gen_ending():
    import urllib.request
    api_key = load_api_key()
    voice_id = "W2zHAa9mXG1beuuELFLS"
    text = "ภาพร่างนี้จะกลายเป็นเว็บจริง ต้องผ่านมือใครมาบ้าง? ติดตามตอนที่ 2!"
    raw_mp3 = SCRATCH / "end_v3_new.mp3"
    trim_wav = B / "end_trim_tmp.wav"
    ready_wav = SCRATCH / "end_v3_ready.wav"

    payload = {
        "text": text,
        "model_id": "eleven_v3",
        "language_code": "th",
        "voice_settings": {
            "stability": 0.5,
            "similarity_boost": 0.75,
            "speed": 1.08,
        },
    }
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        raw_mp3.write_bytes(resp.read())

    subprocess.run([
        "ffmpeg", "-y", "-i", str(raw_mp3),
        "-af", "silenceremove=start_periods=1:start_duration=0.02:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-40dB,areverse",
        "-ar", str(SR), "-ac", "2", str(trim_wav),
    ], check=True, capture_output=True)

    mean_db = measure_mean_db(trim_wav)
    gain = max(-10.0, min(10.0, -19.1 - mean_db))
    subprocess.run([
        "ffmpeg", "-y", "-i", str(trim_wav),
        "-af", f"volume={gain:.2f}dB",
        "-ar", str(SR), "-ac", "2", str(ready_wav),
    ], check=True, capture_output=True)

    end_dur = probe_dur(ready_wav)
    print(f"NEW_ENDING: END_DUR={end_dur:.4f}s, mean_db={mean_db:.2f} -> gain={gain:+.2f}dB")
    if end_dur > 5.0:
        raise AssertionError(f"REPLAN: END_DUR={end_dur:.3f}s > 5.0s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--isolate", action="store_true")
    parser.add_argument("--gen-ending", action="store_true")
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.isolate:
        step_isolate()
    if args.gen_ending:
        step_gen_ending()
    if args.build:
        step_build()
