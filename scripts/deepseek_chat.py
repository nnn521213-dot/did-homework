#!/usr/bin/env python3
"""Simple DeepSeek chat client using the OpenAI-compatible API.

Usage:
    python scripts/deepseek_chat.py "请总结一下这个项目的内容"
    python scripts/deepseek_chat.py --model deepseek-reasoner "请解释一下 DID 的基本思路"
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILES = [PROJECT_ROOT / ".env", PROJECT_ROOT / ".env.example"]
DEFAULT_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEFAULT_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")


def load_api_key() -> str:
    """Load the api key from environment variables or supported env files."""
    api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    if api_key:
        return api_key

    for env_file in ENV_FILES:
        if not env_file.exists():
            continue
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if line.startswith("DEEPSEEK_API_KEY="):
                value = line.split("=", 1)[1].strip().strip('"').strip("'")
                if value and value != "your_deepseek_api_key_here":
                    return value

    raise RuntimeError(
        "未找到有效的 DeepSeek API Key。请在项目根目录创建 .env 或填写 .env.example 中的 DEEPSEEK_API_KEY"
    )


def build_payload(prompt: str, model: str) -> dict[str, Any]:
    return {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
    }


def call_deepseek(prompt: str, model: str | None = None, base_url: str | None = None) -> str:
    api_key = load_api_key()
    selected_model = model or DEFAULT_MODEL
    selected_base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")

    endpoint = f"{selected_base_url}/v1/chat/completions"
    payload = build_payload(prompt, selected_model)

    print(f"正在连接 DeepSeek: {selected_model} -> {endpoint}", file=sys.stderr, flush=True)
    socket.setdefaulttimeout(15)

    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"DeepSeek 请求失败，HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"DeepSeek 请求失败，网络错误: {exc.reason}") from exc

    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"DeepSeek 返回格式异常: {body}") from exc

    if not data.get("choices"):
        raise RuntimeError(f"DeepSeek 返回为空: {body}")

    message = data["choices"][0].get("message", {}).get("content", "")
    if isinstance(message, list):
        message = "".join(part.get("text", "") for part in message if isinstance(part, dict))

    return str(message).strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Call the DeepSeek API from this project")
    parser.add_argument("prompt", nargs="*", help="The prompt to send to DeepSeek")
    parser.add_argument("--model", default=None, help="Model name, for example deepseek-chat")
    parser.add_argument("--base-url", default=None, help="Custom base URL")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    prompt = " ".join(args.prompt).strip()
    if not prompt:
        prompt = "请用 50 字左右介绍这个项目。"

    try:
        answer = call_deepseek(prompt, model=args.model, base_url=args.base_url)
    except Exception as exc:  # pragma: no cover - simple CLI wrapper
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    print(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
