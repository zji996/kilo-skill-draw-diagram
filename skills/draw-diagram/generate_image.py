#!/usr/bin/env python3
"""draw-diagram skill：调用 OpenAI gpt-image-2 生成图像。

API 形态依据 OpenAI 官方文档：
  https://platform.openai.com/docs/guides/image-generation
  端点 POST {base}/images/generations
  请求体：model / prompt / size / quality / output_format /
         output_compression / background / moderation / n
  响应：data[0].b64_json（base64）
零第三方依赖，仅用标准库。
"""
import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path


def load_env_file():
    cwd = Path.cwd()
    for d in [cwd, *cwd.parents]:
        f = d / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                os.environ.setdefault(k, v)
            return


def fail(msg, code=1):
    print(f"[draw-diagram] 错误：{msg}", file=sys.stderr)
    sys.exit(code)


def validate_size(size):
    if size == "auto":
        return
    m = re.match(r"^(\d+)x(\d+)$", size)
    if not m:
        fail(f'size 格式错误 "{size}"，应为 WxH（如 1536x1024）或 auto')
    w, h = int(m.group(1)), int(m.group(2))
    if w % 16 != 0 or h % 16 != 0:
        fail(f"size 边长必须是 16 的倍数：{w}x{h}")
    if max(w, h) > 3840:
        fail(f"size 最大边不能超过 3840px：{w}x{h}")
    if max(w, h) / min(w, h) > 3:
        fail(f"size 长短边比不能超过 3:1：{w}x{h}")
    px = w * h
    if px < 655360 or px > 8294400:
        fail(f"size 总像素需在 655360~8294400：{w}x{h}={px}")


def main():
    p = argparse.ArgumentParser(
        description="用 OpenAI gpt-image-2 生成图像（draw-diagram skill）"
    )
    p.add_argument("--prompt", help="出图提示词；省略则从 stdin 读取")
    p.add_argument(
        "--out", required=True, help="输出路径，如 docs/design/assets/fig-01-core.png"
    )
    p.add_argument("--model", default="gpt-image-2", help="图像模型，默认 gpt-image-2")
    p.add_argument(
        "--size",
        default="auto",
        help="尺寸，默认 auto。常用：1024x1024/1536x1024/1024x1536/2048x1152",
    )
    p.add_argument("--quality", default="auto", help="low/medium/high/auto，默认 auto")
    p.add_argument(
        "--format",
        dest="output_format",
        default="png",
        help="输出格式 png/jpeg/webp，默认 png",
    )
    p.add_argument(
        "--compression",
        type=int,
        default=None,
        help="output_compression 0-100，仅 jpeg/webp 有效",
    )
    p.add_argument(
        "--background", default="auto", help="opaque/auto，默认 auto（不支持 transparent）"
    )
    p.add_argument("--moderation", default="auto", help="auto/low，默认 auto")
    p.add_argument("--n", type=int, default=1, help="生成数量，默认 1")
    args = p.parse_args()

    if args.background == "transparent":
        fail("gpt-image-2 不支持 transparent 背景，请用 opaque 或 auto")

    validate_size(args.size)
    if args.compression is not None and not (0 <= args.compression <= 100):
        fail("--compression 需在 0~100 之间")

    load_env_file()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        fail("未找到 OPENAI_API_KEY，请写入仓库根 .env 或 export OPENAI_API_KEY=...")

    if args.prompt:
        prompt = args.prompt
    else:
        prompt = sys.stdin.read().strip()
    if not prompt:
        fail("提示词为空，请用 --prompt 或通过 stdin 提供")

    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    url = f"{base}/images/generations"
    payload = {
        "model": args.model,
        "prompt": prompt,
        "size": args.size,
        "quality": args.quality,
        "output_format": args.output_format,
        "background": args.background,
        "moderation": args.moderation,
        "n": args.n,
    }
    if args.compression is not None:
        payload["output_compression"] = args.compression

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        print(f"[draw-diagram] 请求 {args.model} {args.size} {args.quality} ...")
        with urllib.request.urlopen(req, timeout=300) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", "replace")
        fail(f"OpenAI 返回 HTTP {e.code}：{err}")
    except urllib.error.URLError as e:
        fail(f"请求失败：{e.reason}")

    try:
        obj = json.loads(body)
        item = obj["data"][0]
    except (ValueError, KeyError, IndexError):
        fail(f"无法解析响应：{body[:500]}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if item.get("b64_json"):
        out_path.write_bytes(base64.b64decode(item["b64_json"]))
    elif item.get("url"):
        with urllib.request.urlopen(item["url"], timeout=300) as r:
            out_path.write_bytes(r.read())
    else:
        fail(f"响应中无图像数据：{body[:500]}")

    print(f"[draw-diagram] 已生成：{out_path}")


if __name__ == "__main__":
    main()
