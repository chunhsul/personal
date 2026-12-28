#!/usr/bin/env python3
"""Parse a Scratch 3 .sb3 file or scratch.mit.edu project URL into a readable summary."""

import json
import re
import sys
import urllib.request
import zipfile


def load_project_json(source: str):
    """Load project.json and optional SVG texts from a local .sb3 or Scratch URL."""
    svg_texts = {}
    if re.match(r"^https?://", source):
        m = re.search(r"scratch\.mit\.edu/projects/(\d+)", source)
        if not m:
            raise ValueError(f"Unrecognized Scratch project URL: {source}")
        proj_id = m.group(1)
        meta_url = f"https://api.scratch.mit.edu/projects/{proj_id}"
        req = urllib.request.Request(meta_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            meta = json.loads(resp.read().decode("utf-8"))
        token = meta.get("project_token", "")
        proj_url = f"https://projects.scratch.mit.edu/{proj_id}"
        if token:
            proj_url += f"?token={token}"
        req2 = urllib.request.Request(proj_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req2, timeout=20) as resp2:
            data = json.loads(resp2.read().decode("utf-8"))
        print(f"=== ONLINE SCRATCH PROJECT #{proj_id}: {meta.get('title', '')} ===")
        if meta.get("instructions"):
            print("Instructions:", meta["instructions"])
        return data, svg_texts

    with zipfile.ZipFile(source, "r") as z:
        data = json.loads(z.read("project.json").decode("utf-8"))
        for name in z.namelist():
            if name.endswith(".svg"):
                raw = z.read(name).decode("utf-8", errors="ignore")
                texts = re.findall(r"<tspan[^>]*>([^<]+)</tspan>", raw)
                if not texts:
                    texts = re.findall(r"<text[^>]*>([^<]+)</text>", raw)
                if texts:
                    svg_texts[name] = texts
    return data, svg_texts


def resolve_input(blocks, inp):
    if not inp:
        return "?"
    val = inp[1]
    if isinstance(val, str):
        return format_expr(blocks, val)
    if isinstance(val, list):
        return repr(val[1])
    return repr(val)


def format_expr(blocks, bid):
    if not bid or bid not in blocks:
        return "?"
    b = blocks[bid]
    op = b["opcode"]
    fields = {k: v[0] for k, v in b.get("fields", {}).items()}
    inputs = {k: resolve_input(blocks, v) for k, v in b.get("inputs", {}).items()}
    return f"({op} fields={fields} inputs={inputs})"


def dump_stack(blocks, bid, indent=4):
    while bid and bid in blocks:
        b = blocks[bid]
        op = b["opcode"]
        fields = {k: v[0] for k, v in b.get("fields", {}).items()}
        inputs = {}
        sub1 = None
        sub2 = None
        for k, v in b.get("inputs", {}).items():
            if k == "SUBSTACK":
                sub1 = v[1] if len(v) > 1 and isinstance(v[1], str) else None
            elif k == "SUBSTACK2":
                sub2 = v[1] if len(v) > 1 and isinstance(v[1], str) else None
            else:
                inputs[k] = resolve_input(blocks, v)
        pad = " " * indent
        print(f"{pad}- {op} | fields={fields} | inputs={inputs}")
        if sub1:
            print(f"{pad}  [SUBSTACK]:")
            dump_stack(blocks, sub1, indent + 4)
        if sub2:
            print(f"{pad}  [ELSE]:")
            dump_stack(blocks, sub2, indent + 4)
        bid = b.get("next")


def main():
    if len(sys.argv) < 2:
        print("Usage: parse_scratch3.py <path-to.sb3 | scratch-url>", file=sys.stderr)
        sys.exit(1)

    data, svg_texts = load_project_json(sys.argv[1])
    monitors = [
        {"opcode": m.get("opcode"), "params": m.get("params"), "visible": m.get("visible"), "x": m.get("x"), "y": m.get("y")}
        for m in data.get("monitors", [])
    ]
    print("Visible monitors:", [m for m in monitors if m["visible"]])

    for t in data.get("targets", []):
        print("\n" + "=" * 60)
        print(f"TARGET: {t['name']} (isStage={t['isStage']})")
        if not t["isStage"]:
            print(
                f"  pos=({t.get('x')}, {t.get('y')}), size={t.get('size')}, "
                f"visible={t.get('visible')}, dir={t.get('direction')}, rotStyle={t.get('rotationStyle')}"
            )
        if t.get("variables"):
            print(f"  variables: {t['variables']}")
        if t.get("lists"):
            print(f"  lists: {t['lists']}")
        if t.get("broadcasts"):
            print(f"  broadcasts: {t['broadcasts']}")

        costumes = []
        for c in t.get("costumes", []):
            md5 = c.get("md5ext", "")
            extra = f" text={svg_texts[md5]}" if md5 in svg_texts else ""
            costumes.append(f"{c['name']}({c.get('dataFormat')}){extra}")
        print(f"  costumes: {costumes}")
        print(f"  sounds: {[s['name'] for s in t.get('sounds', [])]}")

        blocks = t.get("blocks", {})
        top_blocks = [bid for bid, b in blocks.items() if isinstance(b, dict) and b.get("topLevel")]
        print(f"  SCRIPTS ({len(top_blocks)}):")
        for idx, bid in enumerate(top_blocks, 1):
            print(f"   Script #{idx}:")
            dump_stack(blocks, bid, indent=4)


if __name__ == "__main__":
    main()
