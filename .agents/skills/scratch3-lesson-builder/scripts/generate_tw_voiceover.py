#!/usr/bin/env python3
"""Generate Taiwanese female medium-pitch MP3 voiceovers and embed them into a single HTML5 slide deck."""

import argparse
import asyncio
import base64
import json
import os
import re
import subprocess
import tempfile

import edge_tts

DEFAULT_VOICE = "zh-TW-HsiaoChenNeural"
DEFAULT_PITCH = "-2Hz"
DEFAULT_RATE = "-3%"


async def synthesize_all(scripts, voice, pitch, rate, tmp_dir):
    async def gen_one(idx, text):
        path = os.path.join(tmp_dir, f"slide_{idx:02d}.mp3")
        comm = edge_tts.Communicate(text, voice, pitch=pitch, rate=rate)
        await comm.save(path)
        with open(path, "rb") as f:
            raw = f.read()
        return idx, raw

    tasks = [gen_one(i + 1, s) for i, s in enumerate(scripts)]
    results = await asyncio.gather(*tasks)
    results.sort(key=lambda x: x[0])
    return results


def main():
    parser = argparse.ArgumentParser(description="Embed Taiwanese female neural voiceovers into HTML5 slides.")
    parser.add_argument("--scripts", required=True, help="Path to JSON array of slide narration strings.")
    parser.add_argument("--template", required=True, help="Path to HTML template containing placeholders.")
    parser.add_argument("--output", required=True, help="Output single-file HTML path.")
    parser.add_argument("--voice", default=DEFAULT_VOICE)
    parser.add_argument("--pitch", default=DEFAULT_PITCH)
    parser.add_argument("--rate", default=DEFAULT_RATE)
    args = parser.parse_args()

    with open(args.scripts, "r", encoding="utf-8") as f:
        scripts = json.load(f)
    with open(args.template, "r", encoding="utf-8") as f:
        html = f.read()

    assert "__AUDIO_DATA_PLACEHOLDER__" in html, "Missing __AUDIO_DATA_PLACEHOLDER__"
    assert "__SCRIPTS_DATA_PLACEHOLDER__" in html, "Missing __SCRIPTS_DATA_PLACEHOLDER__"

    with tempfile.TemporaryDirectory() as tmp_dir:
        results = asyncio.run(synthesize_all(scripts, args.voice, args.pitch, args.rate, tmp_dir))

    audio_data = []
    total_mp3 = 0
    for idx, raw in results:
        total_mp3 += len(raw)
        audio_data.append("data:audio/mpeg;base64," + base64.b64encode(raw).decode("ascii"))
        print(f"Slide {idx:02d}: {len(raw)/1024:.1f} KB")

    final_html = html.replace(
        "__AUDIO_DATA_PLACEHOLDER__", json.dumps(audio_data)
    ).replace(
        "__SCRIPTS_DATA_PLACEHOLDER__", json.dumps(scripts, ensure_ascii=False)
    )

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(final_html)

    ext_urls = re.findall(r'https?://[^\s"\'<>]+', final_html)
    print(f"Total MP3: {total_mp3/1024/1024:.2f} MB | Final HTML: {os.path.getsize(args.output)/1024/1024:.2f} MB")
    print(f"External URLs found: {len(ext_urls)}")

    m = re.search(r"<script>([\s\S]*?)</script>", final_html)
    if m:
        with tempfile.NamedTemporaryFile(suffix=".js", mode="w", delete=False) as tf:
            tf.write(m.group(1))
            js_path = tf.name
        res = subprocess.run(["node", "--check", js_path], capture_output=True, text=True)
        os.unlink(js_path)
        if res.returncode != 0:
            raise RuntimeError(f"JavaScript syntax error:\n{res.stderr}")
        print("JS syntax check: OK")


if __name__ == "__main__":
    main()
