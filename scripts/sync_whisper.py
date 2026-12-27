import json
import os
import re
import subprocess
import sys

VO_PATH = "public/audio/vo.mp3"
OUT_JSON = "src/data/sync.json"

def get_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ], text=True).strip()
    return float(out)

def main():
    if not os.path.exists(VO_PATH):
        print(f"Missing {VO_PATH}", file=sys.stderr)
        sys.exit(1)

    vo_dur = get_duration(VO_PATH)
    total_dur = round(vo_dur + 0.66, 2)

    os.makedirs("/tmp/whisper_out", exist_ok=True)
    subprocess.run([
        "whisper", VO_PATH,
        "--model", "base.en",
        "--output_format", "json",
        "--word_timestamps", "True",
        "--output_dir", "/tmp/whisper_out"
    ], check=True)

    with open("/tmp/whisper_out/vo.json", "r", encoding="utf-8") as f:
        raw = json.load(f)

    words = []
    for seg in raw.get("segments", []):
        for w in seg.get("words", []):
            txt = w["word"].strip()
            if txt:
                words.append({
                    "word": txt.lower(),
                    "clean": re.sub(r"[^a-z0-9']+", "", txt.lower()),
                    "start": round(float(w["start"]), 3),
                    "end": round(float(w["end"]), 3),
                })

    if not words:
        print("No words detected; keeping existing sync.json")
        return

    chunks = []
    buf = []
    for w in words:
        buf.append(w)
        ends_punct = bool(re.search(r"[?.!,;:]$", w["word"]))
        char_len = sum(len(x["word"]) + 1 for x in buf)
        if len(buf) >= 3 or (ends_punct and len(buf) >= 2) or char_len >= 19:
            chunks.append({
                "start": buf[0]["start"],
                "end": buf[-1]["end"],
                "text": " ".join(x["word"] for x in buf)
            })
            buf = []
    if buf:
        chunks.append({
            "start": buf[0]["start"],
            "end": buf[-1]["end"],
            "text": " ".join(x["word"] for x in buf)
        })

    cursor = 0
    def find_next(phrase_options, fallback_t, min_t=0.0):
        nonlocal cursor
        for i in range(cursor, len(words)):
            w0 = words[i]["clean"]
            w1 = words[i + 1]["clean"] if i + 1 < len(words) else ""
            pair = f"{w0} {w1}".strip()
            for opt in phrase_options:
                if " " in opt:
                    if pair == opt and words[i]["start"] >= min_t:
                        cursor = i + 1
                        return round(max(min_t, words[i]["start"] - 0.08), 3)
                else:
                    if w0 == opt and words[i]["start"] >= min_t:
                        cursor = i + 1
                        return round(max(min_t, words[i]["start"] - 0.08), 3)
        return round(max(min_t, fallback_t), 3)

    shots = {}
    shots["s01_hook"]             = 0.0
    shots["s02_min1_charge"]      = find_next(["minute one", "minute"], 2.70, 1.5)
    shots["s03_thor_down"]        = find_next(["thor is", "struggling"], 6.55, shots["s02_min1_charge"] + 2.2)
    shots["s04_peter_swing"]      = find_next(["peter swings", "swings past", "swings"], 10.10, shots["s03_thor_down"] + 1.8)
    shots["s05_peter_lift"]       = find_next(["he reaches", "reaches out", "lifts"], 13.15, shots["s04_peter_swing"] + 1.4)
    shots["s06_everyone_freeze"]  = find_next(["everyone freezes", "everyone", "freezes"], 14.60, shots["s05_peter_lift"] + 0.9)
    shots["s07_min2_lightning"]   = find_next(["minute two", "minute"], 17.55, shots["s06_everyone_freeze"] + 1.6)
    shots["s08_web_combo"]        = find_next(["he now", "now has", "powers"], 20.90, shots["s07_min2_lightning"] + 1.8)
    shots["s09_thanos_charge"]    = find_next(["thanos charges", "charges at"], 25.20, shots["s08_web_combo"] + 2.0)
    shots["s10_thanos_pushed"]    = find_next(["for the", "first time", "pushed"], 28.55, shots["s09_thanos_charge"] + 1.6)
    shots["s11_min3_thor_smile"]  = find_next(["minute three", "minute"], 30.90, shots["s10_thanos_pushed"] + 1.3)
    shots["s12_lightning_strike"] = find_next(["peter swings", "unleashes", "massive"], 35.00, shots["s11_min3_thor_smile"] + 2.0)
    shots["s13_min4_sword"]       = find_next(["minute four", "minute"], 39.95, shots["s12_lightning_strike"] + 2.2)
    shots["s14_cap_catch"]        = find_next(["just before", "captain america", "catches"], 44.20, shots["s13_min4_sword"] + 2.2)
    shots["s15_peter_steve_look"] = find_next(["peter looks", "looks at"], 48.60, shots["s14_cap_catch"] + 2.2)
    shots["s16_thor_punchline"]   = find_next(["thor looks", "both of", "wait"], 50.80, shots["s15_peter_steve_look"] + 1.1)

    manifest = {
        "fps": 60,
        "voDurationSeconds": round(vo_dur, 3),
        "durationSeconds": total_dur,
        "shots": shots,
        "subtitles": chunks,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print("Whisper synced successfully. Shots:", json.dumps(shots, indent=2))

if __name__ == "__main__":
    main()
