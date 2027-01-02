"""등대마을 탐정단 목소리 만들기.

lines.json 의 대사를 Gemini 나 OpenAI 음성으로 녹음하고, 게임이 읽는 voice0~7.bin 으로 묶습니다.
- VOICE_PROVIDER 로 고릅니다(gemini, openai). 열쇠는 환경 변수 GOOGLE_API_KEY, OPENAI_API_KEY 로만 받습니다.
- OpenAI 는 한 줄씩 녹음합니다. Gemini 는 요청 수를 아끼려고 한 배역의 대사 여러 줄을 한 번에 녹음해 voice/raw 에 두고
  받아쓰기와 쉬는 자리를 맞춰 한 줄씩 자릅니다. 이미 녹음한 묶음은 다시 요청하지 않습니다.
- 한 배역의 대사가 모두 준비돼야 게임에 넣습니다. 그 전까지 그 배역은 voice/base 의 기본 녹음을 그대로 써서,
  한 인물의 목소리가 중간에 바뀌지 않습니다.
"""
import base64, difflib, hashlib, json, os, pathlib, re, struct, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
PROVIDER = (os.environ.get("VOICE_PROVIDER") or "gemini").strip().lower()
if PROVIDER not in ("gemini", "openai"):
    raise SystemExit("VOICE_PROVIDER 는 gemini 나 openai 여야 해요.")
OPENAI = PROVIDER == "openai"
MODEL = os.environ.get("OPENAI_TTS_MODEL" if OPENAI else "GEMINI_TTS_MODEL") or ("gpt-4o-mini-tts" if OPENAI else "gemini-3.8-flash-tts")
KEY_NAME = "OPENAI_API_KEY" if OPENAI else "GOOGLE_API_KEY"
KEY = os.environ.get(KEY_NAME, "").strip()

# 목소리 이름, 기본 말투. 나이나 성별은 말투에 적지 않고 목소리와 높이로 맞춥니다.
CAST = {
    "bori": ("Leda", "bright, high, playful and brave"),
    "huhu": ("Laomedeia", "lively, warm, curious, a little quirky"),
    "kong": ("Puck", "easygoing, sleepy, goofy, high and light"),
    "dalsu": ("Algenib", "slow, deep, gentle storytelling"),
    "toto": ("Zephyr", "soft, high, shy and innocent"),
    "mei": ("Vindemiatrix", "slow, tender, warm"),
    "peli": ("Sadachbia", "friendly, flustered, slightly out of breath"),
    "mole": ("Fenrir", "shy, earnest, high and light"),
    "whale": ("Achernar", "very soft, high, trembling"),
    "whaleM": ("Aoede", "deeply relieved, warm and loving"),
}
MOOD = {
    "happy": "delighted, smiling", "cheer": "thrilled, cheering", "sad": "sad, close to tears", "shake": "scared but trying to be brave",
    "think": "thinking aloud", "look": "hushed and curious", "point": "excited, pointing something out", "wave": "friendly greeting", "nod": "reassuring", "": "",
}
OPENAI_CAST = {
    "bori": ("nova", "A brave, cheerful seven-year-old child detective. Bright, high, energetic."),
    "huhu": ("fable", "A clever, quirky inventor. Lively, warm and curious."),
    "kong": ("verse", "An easygoing, sleepy, goofy little boy. High, light voice."),
    "dalsu": ("onyx", "An old grandfather telling a bedtime tale. Slow, deep, tender."),
    "toto": ("shimmer", "A tiny, shy five-year-old child. Soft, high, innocent."),
    "mei": ("sage", "A kind elderly grandmother. Slow, gentle, warm."),
    "peli": ("ash", "A friendly, flustered mail carrier, a little out of breath."),
    "mole": ("echo", "A shy, earnest young boy. High, light voice."),
    "whale": ("coral", "A lost four-year-old child. Very soft, high, trembling."),
    "whaleM": ("marin", "A mother who has just found her child. Deeply relieved, loving."),
}
BATCH = 720  # 한 번에 녹음할 글자 수
SAY = [("1, 2, 3, 4, 5!", "일, 이, 삼, 사, 오!"), ("1부터 5까지", "일부터 오까지"), ("3번 집", "삼 번 집"),
       ("2번 쳐", "두 번 쳐"), ("3번 쳐", "세 번 쳐"), ("4번 쳐", "네 번 쳐")]


def spoken(text):
    for a, b in SAY:
        text = text.replace(a, b)
    return text


def style(line):
    if OPENAI:
        mood = MOOD.get(line.get("a", ""), "")
        return " ".join(filter(None, [OPENAI_CAST[line["k"]][1], f"Right now: {mood}." if mood else "",
                                      "Speak natural Korean, acted like a Korean animated children's show, clear for a six-year-old. Say only the given line."]))
    return ", ".join(filter(None, [CAST[line["k"]][1], MOOD.get(line.get("a", ""), "")]))


def voice(line):
    return (OPENAI_CAST if OPENAI else CAST)[line["k"]][0]


def name(line):
    raw = "|".join([MODEL, voice(line), style(line), line["t"]])
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def clip(line):
    return HERE / PROVIDER / (name(line) + ".mp3")


def chunks(mine):
    """이야기 순서대로 한 번에 녹음할 만큼씩 묶습니다."""
    size = sum(len(l["t"]) for l in mine)
    parts = max(1, -(-size // BATCH))
    out, now, used = [], [], 0
    for l in mine:
        now.append(l)
        used += len(l["t"])
        if used >= size / parts:
            out.append(now)
            now, used = [], 0
    if now:
        out.append(now)
    return out


def plan(lines):
    """배역마다 녹음할 묶음. 이미 일부가 있으면 새로 생긴 대사만 묶습니다."""
    out = []
    for k in CAST:
        mine = [l for l in lines if l["k"] == k]
        new = [l for l in mine if not clip(l).exists()]
        out += chunks(new if len(new) < len(mine) else mine) if new else []
    return out


def raw_path(batch):
    return HERE / "raw" / (batch[0]["k"] + "-" + hashlib.md5("".join(map(name, batch)).encode()).hexdigest()[:10] + ".mp3")


class Limit(Exception):
    pass


def request(batch):
    parts = [{"text": spoken(l["t"]) + (" <long pause>" if l is not batch[-1] else ""), "speechMetadata": {"style": style(l)}} for l in batch]
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": voice(batch[0])}}},
    }
    data = json.loads(send(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", body, {"x-goog-api-key": KEY}))
    got = [p["inlineData"] for c in data.get("candidates") or [] for p in (c.get("content") or {}).get("parts") or [] if (p.get("inlineData") or {}).get("data")]
    if not got:
        raise Limit("Gemini 가 소리를 돌려주지 않았어요.")
    return b"".join(pcm(base64.b64decode(g["data"]), g.get("mimeType", "")) for g in got)


def request_openai(line):
    body = {"model": MODEL, "voice": voice(line), "input": spoken(line["t"]), "instructions": style(line), "response_format": "wav"}
    return send("https://api.openai.com/v1/audio/speech", body, {"Authorization": "Bearer " + KEY})


def send(url, body, headers):
    """잠깐 막힌 것과 오늘 한도가 끝난 것을 구분합니다. 하루 한도라는 표시가 있어도 한 번은 쉬었다가 다시 해 봅니다."""
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    daily = 0
    for turn in range(9):
        try:
            with urllib.request.urlopen(req, timeout=300) as res:
                return res.read()
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")
            if "insufficient_quota" in msg:
                raise Limit("OpenAI 계정에 충전된 금액이 없어요. platform.openai.com 의 Billing 에서 충전해 주세요.")
            if e.code == 429:
                ids = re.findall(r'"quota(?:Id|Value)":\s*"([^"]+)"', msg)
                wait = re.search(r'"retryDelay":\s*"(\d+)', msg)
                wait = min(70, int(wait.group(1)) + 2) if wait else min(70, 15 * (turn + 1))
                print("   잠시 막힘:", " ".join(ids) or msg[:200].replace("\n", " "), f"/ {wait}초 쉼", flush=True)
                daily += any("PerDay" in x for x in ids)
                if daily >= 3:
                    raise Limit("오늘 쓸 수 있는 무료 사용량을 다 썼어요.")
                time.sleep(wait)
            elif e.code in (500, 502, 503, 504):
                time.sleep(5 * (turn + 1))
            elif e.code in (401, 403):
                raise SystemExit(f"열쇠를 확인해 주세요({KEY_NAME}). 응답 {e.code}")
            else:
                raise SystemExit(f"음성 서비스 오류 {e.code}: {msg[:600]}")
        except (urllib.error.URLError, TimeoutError):
            time.sleep(5 * (turn + 1))
    raise Limit("응답이 계속 늦어서 여기까지만 저장했어요.")


def pcm(raw, mime):
    """응답 소리를 24kHz 한 채널로 맞춥니다."""
    rate = re.search(r"rate=(\d+)", mime)
    src = ["-i", "-"] if raw[:4] == b"RIFF" else ["-f", "s16le", "-ar", rate.group(1) if rate else "24000", "-ac", "1", "-i", "-"]
    return subprocess.run(["ffmpeg", "-v", "error", *src, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"], input=raw, capture_output=True, check=True).stdout


def load(path, rate=24000):
    import numpy as np
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(rate), "-"], capture_output=True, check=True).stdout, np.float32)


def pitch(a, rate=16000):
    """말소리 높이의 가운데 값(Hz)."""
    import numpy as np
    out = []
    for i in range(0, len(a) - 1024, 480):
        x = a[i:i + 1024] - a[i:i + 1024].mean()
        if np.sqrt((x ** 2).mean()) < 0.03:
            continue
        f = np.fft.rfft(x, 4096)
        c = np.fft.irfft(f * f.conj())[:400]
        j = 29 + int(np.argmax(c[29:190]))
        if c[j] > 0.5 * c[0]:
            out.append(rate / j)
    return float(np.median(out)) if out else 0.0


_asr = None


def hear(a):
    """16kHz 소리를 받아씁니다."""
    global _asr
    if _asr is None:
        import sherpa_onnx
        d = os.environ.get("ASR_DIR", "asr")
        _asr = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=d + "/model.int8.onnx", tokens=d + "/tokens.txt", language="ko", use_itn=False, num_threads=2)
    q = _asr.create_stream()
    q.accept_waveform(16000, a)
    _asr.decode_stream(q)
    return q.result.text


def only_ko(t):
    return re.sub(r"[^가-힣]", "", t)


def same(a, b):
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a or b else 0.0


def split(path, batch):
    """쉬는 자리에서 조각낸 뒤, 받아쓴 글이 대사와 가장 잘 맞도록 조각을 줄마다 나눠 줍니다. [(시작초, 끝초, 일치도)]"""
    import numpy as np
    a = load(path, 16000)
    hop = 160
    env = np.array([np.sqrt((a[i:i + 400] ** 2).mean()) for i in range(0, max(1, len(a) - 400), hop)])
    loud = env > max(0.006, np.percentile(env, 95) * 0.045)
    chunks, start, quiet = [], None, 0
    for i, v in enumerate(list(loud) + [False] * 30):
        if v:
            start = i if start is None else start
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet >= 16:
                if i - quiet - start >= 6:
                    chunks.append((start, i - quiet + 1))
                start, quiet = None, 0
    text = [only_ko(hear(a[max(0, s * hop - 1600):e * hop + 1600])) for s, e in chunks]
    want = [only_ko(spoken(l["t"])) for l in batch]
    N, M = len(chunks), len(batch)
    best = [[-1e9] * (M + 1) for _ in range(N + 1)]
    back = [[0] * (M + 1) for _ in range(N + 1)]
    best[0][0] = 0
    for j in range(1, M + 1):
        for i in range(1, N + 1):
            joined = ""
            for g in range(i - 1, max(-1, i - 12), -1):
                joined = text[g] + joined
                if len(joined) > len(want[j - 1]) * 2 + 12:
                    break
                if best[g][j - 1] < -1e8:
                    continue
                gap = max((chunks[q + 1][0] - chunks[q][1] for q in range(g, i - 1)), default=0) * 0.01
                v = best[g][j - 1] + same(joined, want[j - 1]) * (1 + len(want[j - 1]) / 20) - 0.05 * gap
                if v > best[i][j]:
                    best[i][j], back[i][j] = v, g
    if best[N][M] < -1e8:
        return None
    out, i = [], N
    for j in range(M, 0, -1):
        g = back[i][j]
        s, e = chunks[g][0] * hop / 16000, chunks[i - 1][1] * hop / 16000
        out.append((s, e, same("".join(text[g:i]), want[j - 1])))
        i = g
    return out[::-1]


def tune(paths, batch):
    """녹음 높이를 처음에 고른 기본 목소리 쪽으로 옮길 비율."""
    import numpy as np
    mine = float(np.median([p for p in (pitch(load(f, 16000)) for f in paths) if p] or [0]))
    goal = float(np.median([pitch(load(HERE / "base" / (l["h"] + ".mp3"), 16000)) for l in batch]))
    up = float(np.clip((goal / mine) ** 0.75, 0.88, 1.38)) if mine and goal else 1.0
    if batch[0]["k"] in ("bori", "kong", "toto", "mole", "whale"):  # 아이 역할은 더 낮추지 않습니다
        up = max(1.0, up)
    return mine, goal, 1.0 if abs(up - 1) < 0.05 else up


def finish(src, out, up, s=0, e=None):
    f = (f"atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS" if e else
         "silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-46dB:start_silence=0.12,areverse")
    if up != 1:
        f += f",asetrate={24000 * up:.0f},aresample=24000,atempo={1 / up:.4f}"
    f += ",loudnorm=I=-17:TP=-1.5:LRA=9,aresample=24000,afade=t=in:d=0.012,areverse,afade=t=in:d=0.05,areverse"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "aresample=24000," + f, "-ac", "1", "-b:a", "64k", "-write_xing", "0", "-id3v2_version", "0", str(out)], check=True)


def one_by_one(lines):
    """OpenAI: 한 줄씩 녹음하고, 대사와 많이 다르면 한 번 더 녹음합니다."""
    for k in CAST:
        mine = [l for l in lines if l["k"] == k]
        if not mine or all(clip(l).exists() for l in mine):
            continue
        raws, marks = [], []
        for l in mine:
            f = HERE / "raw" / f"openai-{k}-{name(l)}.mp3"
            best = None
            while not f.exists():
                sound = request_openai(l)
                tmp = f.with_suffix(".tmp.mp3")
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "-", "-ar", "24000", "-ac", "1", "-b:a", "96k", str(tmp)], input=sound, check=True)
                q = same(only_ko(hear(load(tmp, 16000))), only_ko(spoken(l["t"])))
                if best is None and q < 0.75:
                    best = q
                    tmp.replace(f.with_suffix(".first.mp3"))
                    continue
                first = f.with_suffix(".first.mp3")
                if best is not None and best > q:
                    first.replace(f)
                    tmp.unlink()
                else:
                    tmp.replace(f)
                    first.unlink(missing_ok=True)
                marks.append(max(q, best or 0))
            raws.append(f)
        at, goal, up = tune(raws, mine)
        for l, f in zip(mine, raws):
            finish(f, clip(l), up)
        score = f", 일치도 평균 {sum(marks) / len(marks):.2f}, 가장 낮은 값 {min(marks):.2f}" if marks else ""
        print(f"   {k}: {len(mine)}줄, 높이 {at:.0f}Hz → 기준 {goal:.0f}Hz (x{up:.2f}){score}", flush=True)


def cut(path, batch, tone):
    """묶음을 잘라 줄마다 저장합니다. 높이는 처음에 고른 기본 목소리에 가깝게, 한 배역 안에서는 모두 똑같이 맞춥니다."""
    import numpy as np
    at = split(path, batch)
    if not at:
        return 0
    mine, goal, up = tone
    total, ok = duration(path), 0
    for n, (l, (s, e, score)) in enumerate(zip(batch, at)):
        if score < (0.35 if l["t"].count("…") > 2 else 0.5):  # 잠꼬대는 받아쓰기가 어려워 기준을 낮춥니다
            print("   다시 녹음할 줄:", round(score, 2), l["t"][:30])
            continue
        s, e = max(0, s - 0.06, at[n - 1][1] + 0.02 if n else 0), min(total, e + 0.16)
        finish(path, clip(l), up, s, e)
        ok += 1
    print(f"   {batch[0]['k']}: {ok}/{len(batch)}줄, 높이 {mine:.0f}Hz → 기준 {goal:.0f}Hz (x{up:.2f}), 일치도 평균 {np.mean([x[2] for x in at]):.2f}", flush=True)
    return ok


def duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return round(float(r.stdout.strip() or 0), 2)


def pack(lines):
    used = 0
    # 한자 대사(7번 묶음)는 이야기 대사와 따로 셉니다. 아직 녹음 전이어도 이야기 목소리는 그대로 둡니다.
    part = lambda l: (l["k"], l["c"] == 7)
    done = {p for p in {part(l) for l in lines} if all(clip(l).exists() for l in lines if part(l) == p)}
    for c in range(8):
        blob, head = bytearray(), {}
        for l in lines:
            if l["c"] != c:
                continue
            g, b = clip(l), HERE / "base" / (l["h"] + ".mp3")
            f = g if part(l) in done else b
            if not f.exists():
                continue
            used += f is g
            d = f.read_bytes()
            head[l["k"] + "|" + l["t"]] = [len(blob), len(d), duration(f)]
            blob += d
        j = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        (ROOT / f"voice{c}.bin").write_bytes(struct.pack("<I", len(j)) + j + bytes(blob))
    print(f"묶기 완료: {len(lines)}줄 중 {PROVIDER} {used}줄, 바뀐 배역: {", ".join(k + (" 한자" if h else "") for k, h in sorted(done)) or "아직 없음"}")


if __name__ == "__main__":
    lines = json.loads((HERE / "lines.json").read_text("utf-8"))
    (HERE / PROVIDER).mkdir(exist_ok=True)
    only = set(filter(None, os.environ.get("ONLY", "").replace(" ", "").split(",")))
    if "--pack" not in sys.argv:
        if not KEY:
            raise SystemExit(KEY_NAME + " 가 없어요. 저장소 Settings > Secrets and variables > Actions 에 등록해 주세요.")
        (HERE / "raw").mkdir(exist_ok=True)
        open_ = [b for b in plan(lines) if not only or b[0]["k"] in only]
        tones_at = HERE / PROVIDER / "tone.json"
        tones = json.loads(tones_at.read_text()) if tones_at.exists() else {}
        try:
            if OPENAI:
                one_by_one([l for l in lines if not only or l["k"] in only])
                open_ = []
            def record(b):
                f = raw_path(b)
                if not f.exists():
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1", "-i", "-", "-b:a", "128k", str(f)], input=request(b), check=True)
                    print("녹음:", f.name, len(b), "줄", duration(f), "초", flush=True)
                return f

            for k in dict.fromkeys(b[0]["k"] for b in open_):
                mine = [b for b in open_ if b[0]["k"] == k]
                files = [record(b) for b in mine]
                tone = tune(files, sum(mine, []))
                if k in tones:  # 나중에 더한 대사도 처음 녹음과 같은 비율로
                    tone = (*tone[:2], tones[k])
                tones[k] = tone[2]
                tones_at.write_text(json.dumps(tones, indent=0))
                for f, b in zip(files, mine):
                    cut(f, b, tone)
                    rest = [l for l in b if not clip(l).exists()]
                    if rest and len(rest) < len(b):
                        cut(record(rest), rest, tone)
        except Limit as e:
            print(e, "나중에 다시 실행하면 이어서 녹음해요.")
    pack(lines)
