"""등대마을 탐정단 목소리 만들기.

lines.json 의 대사를 Gemini 음성으로 녹음하고, 게임이 읽는 voice0~6.bin 으로 묶습니다.
- 열쇠는 환경 변수 GOOGLE_API_KEY 로만 받습니다. 파일이나 기록에 남기지 않습니다.
- 이미 녹음한 대사는 건너뜁니다. 사용량 제한에 걸리면 거기까지만 저장하고, 나중에 이어서 합니다.
- 한 배역의 대사가 모두 녹음돼야 게임에 넣습니다. 그 전까지 그 배역은 voice/base 의 기본 녹음을 그대로 써서,
  한 인물의 목소리가 중간에 바뀌지 않습니다.
"""
import base64, hashlib, json, os, pathlib, re, struct, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
MODEL = os.environ.get("GEMINI_TTS_MODEL") or "gemini-3.8-flash-tts"
KEY = os.environ.get("GOOGLE_API_KEY", "").strip()

# 목소리 이름, 배역 설명
CAST = {
    "bori": ("Leda", "A brave, cheerful seven-year-old otter detective. Bright, high, childlike voice, full of energy."),
    "huhu": ("Laomedeia", "A clever, slightly quirky owl inventor. Lively, warm and curious, like a favourite science teacher."),
    "kong": ("Puck", "A strong but sleepy little turtle boy. Easygoing, a bit goofy, lovable childlike voice."),
    "toto": ("Zephyr", "A tiny, shy seal pup, about five years old. Soft, high, innocent child voice."),
    "mei": ("Vindemiatrix", "A kind elderly goat grandmother. Slow, gentle, warm, slightly shaky old voice."),
    "dalsu": ("Algenib", "An old otter lighthouse keeper telling a bedtime tale. Deep, gravelly, tender grandfather voice."),
    "peli": ("Sadachbia", "A friendly, flustered pelican postman. Middle-aged, comic, a little out of breath."),
    "mole": ("Fenrir", "A shy young mole boy in a hard hat. Earnest, a bit nervous."),
    "whale": ("Achernar", "A lost baby whale, about four years old. Very small, soft, trembling toddler voice."),
    "whaleM": ("Aoede", "A mother whale who has just found her child. Deep relief, warm and loving."),
}
MOOD = {
    "happy": "Delighted, smiling while speaking.", "cheer": "Thrilled and cheering, big energy.", "sad": "Sad, on the verge of tears.",
    "shake": "Scared but pretending to be brave.", "think": "Thinking aloud, curious.", "look": "Noticing something, hushed and curious.",
    "point": "Pointing something out with excitement.", "wave": "Friendly greeting.", "nod": "Warm and reassuring.", "": "",
}
SAY = [("1, 2, 3, 4, 5!", "일, 이, 삼, 사, 오!"), ("1부터 5까지", "일부터 오까지"), ("3번 집", "삼 번 집"),
       ("2번 쳐", "두 번 쳐"), ("3번 쳐", "세 번 쳐"), ("4번 쳐", "네 번 쳐")]


def spoken(text):
    for a, b in SAY:
        text = text.replace(a, b)
    return text


def style(line):
    mood = MOOD.get(line.get("a", ""), "")
    return f"{CAST[line['k']][1]} {mood} Natural Korean, acted like a top Korean animated children's show. Clear for a six-year-old."


def name(line):
    raw = "|".join([MODEL, CAST[line["k"]][0], style(line), line["t"]])
    return hashlib.md5(raw.encode()).hexdigest()[:12]


class Limit(Exception):
    pass


def request(line):
    body = {
        "contents": [{"role": "user", "parts": [{"text": spoken(line["t"]), "speechMetadata": {"style": style(line)}}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": CAST[line["k"]][0]}}},
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
        json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": KEY})
    for turn in range(7):
        try:
            with urllib.request.urlopen(req, timeout=90) as res:
                data = json.load(res)
            for c in data.get("candidates") or []:
                for p in (c.get("content") or {}).get("parts") or []:
                    a = p.get("inlineData") or {}
                    if a.get("data"):
                        return base64.b64decode(a["data"]), a.get("mimeType", "")
            time.sleep(4)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if e.code == 429:
                if re.search(r"PerDay|per day|daily", msg, re.I):
                    raise Limit("오늘 쓸 수 있는 무료 사용량을 다 썼어요.")
                wait = re.search(r'"retryDelay":\s*"(\d+)', msg)
                time.sleep(min(70, int(wait.group(1)) + 2 if wait else 15 * (turn + 1)))
            elif e.code in (500, 502, 503, 504):
                time.sleep(5 * (turn + 1))
            else:
                raise SystemExit(f"Gemini 오류 {e.code}: {msg[:600]}")
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (turn + 1))
    raise Limit("응답이 계속 늦어서 여기까지만 저장했어요.")


def encode(raw, mime, out):
    if raw[:4] == b"RIFF":
        src = ["-i", "-"]
    else:
        rate = re.search(r"rate=(\d+)", mime)
        src = ["-f", "s16le", "-ar", rate.group(1) if rate else "24000", "-ac", "1", "-i", "-"]
    trim = "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.12,areverse"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-af", trim + ",loudnorm=I=-17:TP=-1.5:LRA=9", "-ac", "1", "-ar", "24000", "-b:a", "56k",
                    "-write_xing", "0", "-id3v2_version", "0", str(out)], input=raw, check=True)


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0), 2)


def pack(lines):
    used = 0
    done = {k for k in CAST if all((HERE / "gemini" / (name(l) + ".mp3")).exists() for l in lines if l["k"] == k)}
    for c in range(7):
        blob, head = bytearray(), {}
        for l in lines:
            if l["c"] != c:
                continue
            g, b = HERE / "gemini" / (name(l) + ".mp3"), HERE / "base" / (l["h"] + ".mp3")
            f = g if l["k"] in done else b
            if not f.exists():
                continue
            used += f is g
            d = f.read_bytes()
            head[l["k"] + "|" + l["t"]] = [len(blob), len(d), duration(f)]
            blob += d
        j = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        (ROOT / f"voice{c}.bin").write_bytes(struct.pack("<I", len(j)) + j + bytes(blob))
    print(f"묶기 완료: {len(lines)}줄 중 Gemini {used}줄, 바뀐 배역: {", ".join(k for k in CAST if k in done) or "아직 없음"}")


if __name__ == "__main__":
    lines = json.loads((HERE / "lines.json").read_text("utf-8"))
    (HERE / "gemini").mkdir(exist_ok=True)
    only = set(filter(None, os.environ.get("ONLY", "").replace(" ", "").split(",")))
    if "--pack" not in sys.argv:
        if not KEY:
            raise SystemExit("GOOGLE_API_KEY 가 없어요. 저장소 Settings > Secrets and variables > Actions 에 등록해 주세요.")
        try:
            order = sorted(lines, key=lambda l: list(CAST).index(l["k"]))
            for i, l in enumerate(order):
                out = HERE / "gemini" / (name(l) + ".mp3")
                if only and l["k"] not in only or out.exists():
                    continue
                raw, mime = request(l)
                encode(raw, mime, out)
                print(i + 1, "/", len(lines), l["k"], l["t"][:24], flush=True)
        except Limit as e:
            print(e, "나중에 다시 실행하면 이어서 녹음해요.")
    pack(lines)
