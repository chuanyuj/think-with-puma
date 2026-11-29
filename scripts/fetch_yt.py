#!/usr/bin/env python3
"""
fetch_yt.py — Think with PUMA YouTube 自動收料腳本

功能：
- 支援讀取 urls.txt（忽略空行與 # 註解）或命令列傳入單一／多個 YouTube URL。
- 僅呼叫本機 yt-dlp 抓取中繼資料與中文字幕（優先人工字幕，無則抓自動字幕 zh-Hant,zh-TW,zh），不下載影音檔。
- 自動去除 YouTube 滾動字幕重複行，依時間每約 30–45 秒合併為一段，段首加上可點擊時間碼
  [HH:MM:SS](https://youtu.be/<id>?t=<整數秒數>)。
- 依 SCHEMA.md 寫入 YAML frontmatter（date / source / url / format / host_or_channel），
  存檔至 raw/youtube/YYYY-MM-DD-<清理後標題>.md；若檔案已存在則跳過不覆蓋。
"""

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_YT_DIR = PROJECT_ROOT / "raw" / "youtube"
DEFAULT_URLS_FILE = PROJECT_ROOT / "urls.txt"

PREFERRED_LANGS = ["zh-Hant", "zh-TW", "zh", "zh-HK", "zh-Hans"]
MIN_PARA_SEC = 30
TARGET_PARA_SEC = 38
MAX_PARA_SEC = 45

TIMESTAMP_RE = re.compile(
    r"(?P<start>(?:\d{2}:)?\d{2}:\d{2}\.\d{3})\s*-->\s*(?P<end>(?:\d{2}:)?\d{2}:\d{2}\.\d{3})"
)
TAG_RE = re.compile(r"<[^>]+>")
SENTENCE_END_RE = re.compile(r"[。！？?!\.…]+$")


def ensure_yt_dlp() -> str:
    candidates = [
        shutil.which("yt-dlp"),
        "/opt/homebrew/bin/yt-dlp",
        "/usr/local/bin/yt-dlp",
        str(Path.home() / ".local" / "bin" / "yt-dlp"),
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    print(
        "[ERROR] 找不到本機 yt-dlp，請先安裝（例如：brew install yt-dlp 或 pip install yt-dlp）。",
        file=sys.stderr,
    )
    sys.exit(1)


def parse_vtt_time(ts: str) -> float:
    parts = ts.split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s)
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s)
    return float(ts)


def format_hms(total_seconds: int) -> str:
    total_seconds = max(0, int(total_seconds))
    h = total_seconds // 3600
    m = (total_seconds % 3600) // 60
    s = total_seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def sanitize_title(title: str, max_len: int = 80) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|#\[\]\r\n\t]+', " ", title)
    cleaned = re.sub(r"\s+", "-", cleaned.strip())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip(".- ")
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip(".- ")
    return cleaned or "untitled"


def format_upload_date(upload_date: Optional[str]) -> str:
    if upload_date and re.fullmatch(r"\d{8}", str(upload_date)):
        s = str(upload_date)
        return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"
    return "0000-00-00"


def detect_format(info: Dict) -> str:
    if info.get("was_live") or info.get("is_live") or info.get("live_status") in ("was_live", "is_live"):
        return "livestream"
    title = (info.get("title") or "").lower()
    if "質詢" in title:
        return "interpellation"
    if "專訪" in title or "訪談" in title:
        return "interview"
    if "直播" in title:
        return "livestream"
    return "video"


def is_native_track(formats: List[Dict]) -> bool:
    """判斷字幕軌道是否為原生語系（非 YouTube tlang= 自動翻譯軌）。"""
    return any("tlang=" not in (f.get("url") or "") for f in formats)


def choose_subtitle_lang(available: Dict) -> Optional[str]:
    """優先挑選原生中文軌道，無則退回自動翻譯的中文軌道。"""
    if not available:
        return None
    keys = list(available.keys())

    # 第一輪：原生非 tlang 中文軌
    for pref in PREFERRED_LANGS:
        for k in keys:
            if (k == pref or k.lower().startswith(pref.lower() + "-")) and is_native_track(available[k]):
                return k

    # 第二輪：任意符合偏好順序的中文軌
    for pref in PREFERRED_LANGS:
        if pref in keys:
            return pref
    for pref in PREFERRED_LANGS:
        for k in keys:
            if k.lower().startswith(pref.lower() + "-") or k.lower() == pref.lower():
                return k
    return None


def fetch_metadata(yt_dlp: str, url: str, cookies_browser: Optional[str] = None) -> Dict:
    cmd = [
        yt_dlp,
        "--skip-download",
        "--dump-single-json",
        "--no-warnings",
        "--no-playlist",
        "--sleep-requests",
        "2",
    ]
    if cookies_browser:
        cmd.extend(["--cookies-from-browser", cookies_browser])
    cmd.append(url)

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"yt-dlp 抓取中繼資料失敗：{res.stderr.strip()}")
    return json.loads(res.stdout)


def download_vtt(
    yt_dlp: str,
    url: str,
    lang: str,
    is_auto: bool,
    tmpdir: Path,
    cookies_browser: Optional[str] = None,
) -> Tuple[Optional[Path], str]:
    out_tpl = str(tmpdir / "%(id)s.%(ext)s")
    cmd = [
        yt_dlp,
        "--skip-download",
        "--no-warnings",
        "--no-playlist",
        "--sleep-requests",
        "2",
        "--sleep-subtitles",
        "5",
        "--sub-langs",
        lang,
        "--sub-format",
        "vtt",
        "-o",
        out_tpl,
    ]
    if cookies_browser:
        cmd.extend(["--cookies-from-browser", cookies_browser])
    if is_auto:
        cmd.append("--write-auto-subs")
    else:
        cmd.append("--write-subs")
    cmd.append(url)

    res = subprocess.run(cmd, capture_output=True, text=True)
    vtt_files = sorted(tmpdir.glob("*.vtt"))
    if res.returncode != 0 or not vtt_files:
        return None, (res.stderr or res.stdout).strip()
    return vtt_files[0], ""


def clean_cue_line(line: str) -> str:
    text = TAG_RE.sub("", line)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def trim_overlap(prev_text: str, new_text: str, min_overlap: int = 4) -> str:
    """若 new_text 開頭與 prev_text 結尾重疊（滾動字幕殘影），裁掉重疊前綴。"""
    max_len = min(len(prev_text), len(new_text))
    for k in range(max_len, min_overlap - 1, -1):
        if prev_text.endswith(new_text[:k]):
            return new_text[k:].strip()
    return new_text


def parse_and_dedupe_vtt(vtt_path: Path) -> List[Tuple[float, float, str]]:
    """
    解析 WebVTT 並去除 YouTube 滾動字幕的重複行。
    回傳 [(start_sec, end_sec, text), ...]。
    """
    raw_text = vtt_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"\r?\n\r?\n+", raw_text)

    deduped: List[Tuple[float, float, str]] = []
    recent_lines: List[str] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        if lines[0].startswith(("WEBVTT", "Kind:", "Language:", "NOTE", "STYLE")):
            continue

        ts_idx = -1
        match = None
        for idx, ln in enumerate(lines):
            m = TIMESTAMP_RE.search(ln)
            if m:
                ts_idx = idx
                match = m
                break
        if match is None:
            continue

        start_sec = parse_vtt_time(match.group("start"))
        end_sec = parse_vtt_time(match.group("end"))
        cue_lines = [clean_cue_line(ln) for ln in lines[ts_idx + 1 :]]
        cue_lines = [ln for ln in cue_lines if ln]

        for line in cue_lines:
            # 1. 完全重複於最近幾行 -> 跳過
            if line in recent_lines[-3:]:
                continue

            # 2. 滾動字幕逐字擴充：新行以前一行開頭 -> 以較長者取代前一行
            if deduped and line.startswith(deduped[-1][2]):
                prev_start, _, _ = deduped[-1]
                deduped[-1] = (prev_start, end_sec, line)
                if recent_lines:
                    recent_lines[-1] = line
                continue

            # 3. 新行已完全包含在前一行尾端 -> 跳過
            if deduped and deduped[-1][2].endswith(line):
                continue

            # 4. 檢查前一行結尾與新行開頭的重疊片段
            if deduped:
                trimmed = trim_overlap(deduped[-1][2], line)
                if not trimmed:
                    continue
                line = trimmed

            deduped.append((start_sec, end_sec, line))
            recent_lines.append(line)
            if len(recent_lines) > 8:
                recent_lines.pop(0)

    return deduped


CJK_SPACE_RE = re.compile(
    r"([\u4e00-\u9fff，。！？、：；「」『』（）《》【】…—])\s+([\u4e00-\u9fff，。！？、：；「」『』（）《》【】…—])"
)


def join_segments(segments: List[str]) -> str:
    """合併同段字幕文字，並清除中文字與中文標點間的多餘空白。"""
    out = ""
    for seg in segments:
        seg = seg.strip()
        if not seg:
            continue
        if not out:
            out = seg
        elif SENTENCE_END_RE.search(out) or out.endswith(("，", "、", "：", "；", ",")):
            out += seg
        else:
            out += " " + seg
    out = CJK_SPACE_RE.sub(r"\1\2", out)
    out = CJK_SPACE_RE.sub(r"\1\2", out)
    return out


def merge_into_paragraphs(
    entries: List[Tuple[float, float, str]],
    video_id: str,
) -> List[str]:
    """依時間每約 30–45 秒合併為一段，段首加上可點擊時間碼。"""
    if not entries:
        return []

    paragraphs: List[str] = []
    para_start = entries[0][0]
    para_segments: List[str] = []
    prev_end = entries[0][1]

    def flush():
        nonlocal para_segments
        if not para_segments:
            return
        sec_int = int(para_start)
        hms = format_hms(sec_int)
        text = join_segments(para_segments)
        paragraphs.append(f"[{hms}](https://youtu.be/{video_id}?t={sec_int}) {text}")
        para_segments = []

    for start_sec, end_sec, text in entries:
        if not para_segments:
            para_start = start_sec
            para_segments.append(text)
            prev_end = end_sec
            continue

        elapsed = start_sec - para_start
        pause_gap = start_sec - prev_end
        prev_text = para_segments[-1]
        ends_sentence = bool(SENTENCE_END_RE.search(prev_text))

        should_split = False
        if elapsed >= MAX_PARA_SEC:
            should_split = True
        elif elapsed >= MIN_PARA_SEC and (ends_sentence or pause_gap >= 1.5):
            should_split = True
        elif elapsed >= TARGET_PARA_SEC:
            should_split = True

        if should_split:
            flush()
            para_start = start_sec
            para_segments = [text]
        else:
            para_segments.append(text)

        prev_end = max(prev_end, end_sec)

    flush()
    return paragraphs


def yaml_escape(val: str) -> str:
    s = str(val).replace("\n", " ").strip()
    if any(ch in s for ch in (":", "#", '"', "'", "[", "]", "{", "}", ",")):
        s = s.replace('"', '\\"')
        return f'"{s}"'
    return s


def process_url(
    yt_dlp: str,
    url: str,
    cookies_browser: Optional[str] = None,
) -> Optional[Path]:
    print(f"[INFO] 正在抓取中繼資料：{url}")
    info = fetch_metadata(yt_dlp, url, cookies_browser=cookies_browser)

    video_id = info.get("id")
    title = info.get("title") or "Untitled"
    channel = info.get("channel") or info.get("uploader") or "Unknown"
    upload_date = format_upload_date(info.get("upload_date"))
    fmt = detect_format(info)
    canonical_url = f"https://www.youtube.com/watch?v={video_id}"

    RAW_YT_DIR.mkdir(parents=True, exist_ok=True)
    safe_title = sanitize_title(title)
    out_path = RAW_YT_DIR / f"{upload_date}-{safe_title}.md"

    if out_path.exists():
        print(f"[SKIP] 檔案已存在（遵守 raw/ 不可變原則）：{out_path.relative_to(PROJECT_ROOT)}")
        return out_path

    # 優先人工字幕，無則抓自動字幕
    manual_lang = choose_subtitle_lang(info.get("subtitles") or {})
    auto_lang = choose_subtitle_lang(info.get("automatic_captions") or {})

    if manual_lang:
        chosen_lang, is_auto, sub_kind = manual_lang, False, "manual"
    elif auto_lang:
        chosen_lang, is_auto, sub_kind = auto_lang, True, "auto"
    else:
        print(f"[WARN] 找不到中文字幕（{', '.join(PREFERRED_LANGS)}）：{url}", file=sys.stderr)
        return None

    print(f"[INFO] 使用字幕：{chosen_lang}（{'人工字幕' if not is_auto else '自動字幕'}）")

    with tempfile.TemporaryDirectory() as tmp:
        vtt_path, err = download_vtt(
            yt_dlp,
            url,
            chosen_lang,
            is_auto,
            Path(tmp),
            cookies_browser=cookies_browser,
        )
        if not vtt_path:
            print(f"[ERROR] 下載字幕失敗（{url}）：\n{err}", file=sys.stderr)
            return None
        entries = parse_and_dedupe_vtt(vtt_path)

    if not entries:
        print(f"[WARN] 字幕解析後無內容：{url}", file=sys.stderr)
        return None

    paragraphs = merge_into_paragraphs(entries, video_id)

    frontmatter = "\n".join(
        [
            "---",
            f"date: {upload_date}",
            "source: youtube",
            f"url: {canonical_url}",
            f"format: {fmt}",
            f"host_or_channel: {yaml_escape(channel)}",
            "---",
        ]
    )

    header_blocks = [
        frontmatter,
        f"# {title}",
        f"> 頻道：{channel}｜影片 ID：`{video_id}`｜字幕來源：`{chosen_lang}`（{sub_kind}）",
    ]

    out_path.write_text("\n\n".join(header_blocks + paragraphs) + "\n", encoding="utf-8")
    print(f"[OK] 已寫入（共 {len(paragraphs)} 段）：{out_path.relative_to(PROJECT_ROOT)}")
    return out_path


def load_urls_from_file(file_path: Path) -> List[str]:
    if not file_path.exists():
        print(f"[ERROR] 找不到網址清單檔：{file_path}", file=sys.stderr)
        sys.exit(1)
    urls: List[str] = []
    for line in file_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        urls.append(stripped)
    return urls


def main() -> None:
    parser = argparse.ArgumentParser(
        description="抓取 YouTube 影片中繼資料與中文字幕，輸出至 raw/youtube/。"
    )
    parser.add_argument(
        "targets",
        nargs="*",
        help="YouTube 網址或網址清單檔路徑（未指定時預設讀取專案根目錄 urls.txt）",
    )
    parser.add_argument(
        "--cookies-from-browser",
        dest="cookies_browser",
        default=None,
        help="選填：從本機瀏覽器載入 Cookie（例如 chrome、safari）以避開 YouTube 429 限流",
    )
    args = parser.parse_args()

    yt_dlp = ensure_yt_dlp()

    urls: List[str] = []
    if not args.targets:
        urls = load_urls_from_file(DEFAULT_URLS_FILE)
    else:
        for t in args.targets:
            p = Path(t)
            if p.is_file():
                urls.extend(load_urls_from_file(p))
            else:
                urls.append(t)

    if not urls:
        print("[INFO] 沒有需要處理的 YouTube 網址。")
        return

    for url in urls:
        try:
            process_url(yt_dlp, url, cookies_browser=args.cookies_browser)
        except Exception as exc:
            print(f"[ERROR] 處理失敗（{url}）：{exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
