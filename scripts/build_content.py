#!/usr/bin/env python3
"""content/ 폴더의 작업물·분류 파일을 모아 사이트가 읽는 content/data.js 를 만든다.

- 관리자(/admin)에서 저장하면 GitHub Actions 가 배포 전에 자동으로 실행한다.
- 내 컴퓨터에서 미리 보려면 이 폴더에서:  python3 scripts/build_content.py
- 비공개(draft) 작업물은 빠지고, 최신순(date 내림차순 → order 오름차순)으로 정렬된다.
- 이미지 가로·세로 크기를 읽어 넣어서 페이지가 로딩 중에 덜컹거리지 않게 한다.
"""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"


def image_size(path):
    """(가로, 세로) 또는 None. PNG·JPEG·GIF·WebP·AVIF 지원, 외부 라이브러리 없음."""
    try:
        b = (ROOT / path).read_bytes()
    except OSError:
        return None
    try:
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", b[16:24])
        if b[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", b[6:10])
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            kind = b[12:16]
            if kind == b"VP8X":
                return (1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little"))
            if kind == b"VP8 ":
                w, h = struct.unpack("<HH", b[26:30])
                return (w & 0x3FFF, h & 0x3FFF)
            if kind == b"VP8L":
                bits = int.from_bytes(b[21:25], "little")
                return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
        if b[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(b):
                if b[i] != 0xFF:
                    i += 1
                    continue
                m = b[i + 1]
                if m == 0xFF:
                    i += 1
                    continue
                if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
                    i += 2
                    continue
                if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", b[i + 5:i + 9])
                    return (w, h)
                i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
        if b[4:8] == b"ftyp" and b[8:12] in (b"avif", b"avis", b"mif1", b"heic"):
            best, i = None, b.find(b"ispe")
            while i != -1:  # 여러 개면(타일·알파) 가장 큰 것이 실제 크기
                w, h = struct.unpack(">II", b[i + 8:i + 16])
                if not best or w * h > best[0] * best[1]:
                    best = (w, h)
                i = b.find(b"ispe", i + 4)
            return best
    except (struct.error, IndexError):
        pass
    return None


def with_size(obj, key):
    size = obj.get(key) and image_size(obj[key])
    if size and size[0] and size[1]:
        obj["w"], obj["h"] = size


def main():
    errors = []
    categories = [c["name"] for c in json.loads((CONTENT / "categories.json").read_text("utf-8"))["categories"]]

    works = []
    for f in sorted((CONTENT / "works").glob("*.json")):
        w = json.loads(f.read_text("utf-8"))
        w.setdefault("id", f.stem)
        if w.get("draft"):
            continue
        for key in ("title", "date", "thumb"):
            if not w.get(key):
                errors.append(f"{f.name}: '{key}' 가 비어 있음")
        for path in [w.get("thumb"), w.get("video")] + [m.get("file") for m in w.get("media", [])] + [m.get("poster") for m in w.get("media", [])]:
            if path and not path.startswith(("http://", "https://")) and not (ROOT / path).exists():
                print(f"  ! {f.name}: 파일을 찾을 수 없음 → {path}", file=sys.stderr)
        w["tags"] = [t for t in w.get("tags", []) if t in categories]
        w["media"] = [m for m in w.get("media", []) if m.get("file")]
        with_size(w, "thumb")
        for m in w["media"]:
            with_size(m, "file")
            if "w" not in m:  # 영상은 첫 화면 이미지 크기로
                with_size(m, "poster")
        works.append(w)

    if errors:
        sys.exit("\n".join(errors))

    # 최신순 → 같은 달이면 order 작은 것 먼저 → 제목순
    works.sort(key=lambda w: w.get("title", ""))
    works.sort(key=lambda w: w.get("order") or 0)
    works.sort(key=lambda w: w.get("date", ""), reverse=True)

    data = json.dumps({"categories": categories, "works": works}, ensure_ascii=False, indent=1)
    (CONTENT / "data.js").write_text(
        "/* 자동 생성 파일 — 직접 수정하지 마세요. scripts/build_content.py 가 만듭니다. */\n"
        f"window.SITE_DATA = {data};\n", "utf-8")
    print(f"content/data.js: 작업물 {len(works)}개, 분류 {len(categories)}개")


if __name__ == "__main__":
    main()
