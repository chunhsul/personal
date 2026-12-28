---
name: scratch3-lesson-builder
description: >-
  Convert a Scratch 3 project (.sb3 file or scratch.mit.edu/projects URL) into
  Taiwanese Traditional Chinese elementary-school (default: 6th grade / 國小六年級)
  HTML5 interactive teaching materials: (1) a standalone offline HTML5 tutorial
  webpage with a playable Canvas simulator, X-ray coordinate radar, authentic
  Scratch 3 colored blocks, progress tracker, quiz, and debugging challenges;
  (2) a single-file offline 16:9 classroom slide deck with embedded Taiwanese
  female medium-pitch voiceover narration (zh-TW-HsiaoChenNeural MP3);
  (3) an offline student ZIP package; and (4) optional publishing to the user's
  GitHub repo (chunhsul/personal) and GitHub Pages. Use whenever the user
  uploads a .sb3 file, shares a scratch.mit.edu URL, or asks to make Scratch
  teaching webpages, Scratch classroom slides with voiceover, or offline
  Scratch lesson packages.
---

# Scratch 3 Lesson Builder（國小程式課教材產生器）

Transform any Scratch 3 project (`.sb3` file or online `scratch.mit.edu/projects/<id>` URL) into a complete, 100% offline-capable Taiwanese elementary school teaching kit.

## Default Preferences

- **Target audience**: 國小六年級學生（繁體中文、親切口語比喻）；若使用者指定其他年級，依該年級調整深度與語氣。
- **Scratch UI terminology**: 嚴格使用 Scratch 3.0 台灣繁體中文官方積木文字與官方分類色票（詳見 [scratch3-zh-tw-blocks.md](./references/scratch3-zh-tw-blocks.md)）。
- **Voiceover style**: 台灣女生中音自然人聲 — Microsoft `edge-tts` `zh-TW-HsiaoChenNeural`，參數 `--pitch="-2Hz"`、`--rate="-3%"`，轉成 Base64 MP3 直接內嵌於單一 HTML 檔（另附 `zh-TW` Web Speech API 備援）。
- **Offline-first**: 產出的教學網頁與有聲簡報皆為 **單一 HTML5 檔案**，**0 個外部 CDN／網址依賴**（純 Vanilla CSS + 內嵌 SVG + HTML5 Canvas + 內嵌 JS/Audio）。
- **Publishing repo** (when requested): `chunhsul/personal`（GitHub Pages 網址 `https://chunhsul.github.io/personal/<slug>/`），並同步更新根目錄 `index.html` 與 `README.md`。

---

## Workflow

### Step 1: Parse the Scratch 3 Project

Run [parse_scratch3.py](./scripts/parse_scratch3.py) on the uploaded `.sb3` path or Scratch URL:

```bash
python3 <skill_dir>/scripts/parse_scratch3.py "<path-to-file.sb3-or-scratch-url>"
```

Carefully inspect the parsed output for:
- Stage backdrop(s), global/local variables, lists, and broadcast messages.
- Every sprite's exact name, `size`, initial `(x, y)`, `rotationStyle`, costumes (including SVG `<text>` content), sounds, and complete block trees.
- **Pedagogical gems for "程式小偵探抓蟲／升級挑戰"**:
  - Mismatches between text instructions and actual block numbers (e.g., 60s vs 50s).
  - Unused assets/sounds bundled in sprites (great for upgrade tasks).
  - Unused/orphan hat blocks, repeated copy-paste scripts (teach parameter reuse), or UX improvements (e.g., `wait` blocking smooth keyboard movement).

### Step 2: Build the Standalone HTML5 Teaching Webpage (`<slug>-tutorial.html`)

Create a standalone `.html` artifact (`UserFacing: true`, `RequestFeedback: false`) using pure Vanilla CSS and inline JS (zero external CDNs) containing:

1. **Sticky top bar** with section jump links and a live lesson completion progress bar (saved in `localStorage`).
2. **Hero banner** summarizing the game story, target grade, and computational thinking goals (座標、廣播、迴圈、條件判斷、隨機取數、變數等).
3. **Section 1 — Live HTML5 `<canvas>` Simulator (480×360)**:
   - Faithfully reproduces the `.sb3` stage, sprites, variable monitors, controls (keyboard + on-screen touch buttons for tablets), and exact numeric behavior.
   - Includes an **"開啟 X 光座標雷達"** toggle showing Scratch axes (`x: -240..240`, `y: -180..180`) and live sprite coordinates.
4. **Section 2 — Stage Setup & Cast Overview**:
   - Stage backdrop, variables, broadcasts (with kid-friendly analogies), and clickable sprite cards showing exact `size` and starting `(x, y)`.
5. **Section 3 — Step-by-Step Scratch 3 Colored Blocks (Tabbed Lessons)**:
   - Authentic CSS Scratch 3 blocks (hat dome, C-blocks, hexagonal booleans, pill numbers, dropdowns, exact category colors).
   - 100% faithful to every real block in the project, paired with plain-language explanations, computational thinking callouts, and "✅ 這關我拼好了！" completion buttons.
   - When two sprites share structure with different parameters, include a side-by-side comparison table and teach Scratch drag-to-copy reuse.
6. **Section 4 — Interactive Concept Quiz (3–4 questions)** with instant feedback and score counter.
7. **Section 5 — 程式小偵探：抓蟲與升級挑戰** based on real findings from Step 1, with collapsible hint/solution panels.

Verify the generated HTML has zero external `http(s)://` links and passes `node --check` on its inline `<script>`.

### Step 3: Build the Single-File 16:9 Voiceover Slide Deck (`<slug>-slides.html`)

1. Design a **10–14 slide** 16:9 (`1280×720` responsive auto-scaled) classroom presentation covering: Cover → Live Interactive Game Demo → Stage/Variables/Broadcasts → Cast Overview → 1–2 slides per sprite's Scratch blocks → Class Interactive Quiz → Detective Debugging & Upgrade Challenges.
2. Write natural, warm, clear **Taiwanese elementary teacher narration scripts** (Traditional Chinese, ~15–25 seconds per slide) into a JSON array (`scripts.json`).
3. Ensure `edge-tts` is installed (`pip install --quiet edge-tts` if missing), then run [generate_tw_voiceover.py](./scripts/generate_tw_voiceover.py) to synthesize all slides with `zh-TW-HsiaoChenNeural` (`--pitch="-2Hz"`, `--rate="-3%"`) and inject the Base64 MP3 data URIs + scripts into the HTML template:

```bash
python3 <skill_dir>/scripts/generate_tw_voiceover.py \
  --scripts scripts.json \
  --template slides_template.html \
  --output <slug>-slides.html
```

4. Include a full **Teacher Presenter Control Bar**:
   - Prev / Next / Page counter / Overview thumbnail grid (`G`) / Fullscreen (`F`).
   - Play/Pause (`Space`/`P`), Replay (`R`), seek bar, speed selector (`0.85x`/`1.0x`/`1.15x`), animated waveform indicator.
   - **自動播音** (auto-play narration on slide change), **自動換頁** (auto-advance when narration finishes), and **💬 字幕** overlay (`S`).
5. Register `<slug>-slides.html` as a `UserFacing: true` artifact and attach it via `attach_project_resource` (`type: "user/file"`) for easy download.

### Step 4: Package Offline Student ZIP (When Requested or as Full Kit)

- Package `<slug>/index.html` + `<slug>/README.txt` (UTF-8 with BOM `\ufeff` for Windows Notepad) into `scratch3-<slug>-offline.zip` using pure ASCII paths inside the ZIP to prevent Windows computer-lab unzip garbling.
- **Do NOT include the finished `.sb3` answer file** inside the student ZIP unless the user explicitly asks for it.
- Verify zero external URLs inside `index.html`, then attach the ZIP via `attach_project_resource`.

### Step 5: Publish to GitHub & GitHub Pages (When Requested)

1. Place files under `/home/antigravity/chunhsul/personal/<slug>/` (`index.html`, optional `slides.html`, optional `scratch3-<slug>-offline.zip`).
2. Update `/home/antigravity/chunhsul/personal/index.html` and `README.md` with cards/links to the new lesson.
3. Commit and push to `main`, ensure GitHub Pages is enabled (`gh api repos/chunhsul/personal/pages`), verify `status == "built"`, and create a `UserFacing: true` `.url.json` bookmark for the published URL.
