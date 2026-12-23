#!/usr/bin/env python3
"""新增一条生图提示词：压缩图片为 WebP（主图1024/q78，缩略480/q72），
以 .webp.b64 文本存仓，并把记录追加到 data/prompts.json。"""
import argparse, base64, hashlib, io, json, textwrap
from datetime import date
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

def compress(raw: bytes, dest: Path, max_dim: int, quality: int):
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((max_dim, max_dim), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=quality, method=6)
    data = buf.getvalue()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(textwrap.wrap(base64.b64encode(data).decode(), 100)) + "\n")
    return im.size, len(data), hashlib.sha256(data).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True); ap.add_argument("--title", required=True)
    ap.add_argument("--prompt", required=True); ap.add_argument("--model", default="通用生图")
    ap.add_argument("--tags", default=""); ap.add_argument("--author", required=True)
    ap.add_argument("--url", required=True); ap.add_argument("--platform", default="X")
    ap.add_argument("--negative", default=""); ap.add_argument("--image", action="append", required=True)
    a = ap.parse_args()

    index_path = ROOT / "data" / "prompts.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() \
        else {"version": 1, "items": []}
    if any(i["id"] == a.id for i in index["items"]):
        raise SystemExit(f"id 已存在: {a.id}")

    images = []
    for n, path in enumerate(a.image, 1):
        raw = Path(path).read_bytes()
        main_rel = f"images/{a.id}/{n:03d}.webp.b64"
        thumb_rel = f"images/{a.id}/{n:03d}-thumb.webp.b64"
        (w, h), size, sha = compress(raw, ROOT / main_rel, 1024, 78)
        _, tsize, _ = compress(raw, ROOT / thumb_rel, 480, 72)
        images.append({"file": main_rel, "thumb": thumb_rel, "width": w, "height": h,
                       "bytes": size, "thumb_bytes": tsize, "sha256": sha,
                       "encoding": "webp-base64"})
        print(f"{path}: {len(raw)//1024}KB -> 主图 {size//1024}KB / 缩略 {tsize//1024}KB")

    index["items"].append({
        "id": a.id, "title": a.title, "prompt": a.prompt, "negative_prompt": a.negative,
        "model": a.model, "tags": [t for t in a.tags.split(",") if t],
        "source": {"platform": a.platform, "author": a.author, "url": a.url},
        "images": images, "created_at": date.today().isoformat(),
        "note": "提示词与示例图来自作者公开分享帖，压缩后收录并保留来源链接；如作者要求删除请联系仓库维护者。"})
    index["count"] = len(index["items"]); index["updated_at"] = date.today().isoformat()
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已写入 {a.id}，共 {index['count']} 条")

if __name__ == "__main__":
    main()
