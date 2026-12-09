"""Reproducible generator for the animated DepEd-PhEng hero banner via PhotoCraft CLI and ffmpeg."""

from __future__ import annotations

import argparse
import base64
import io
import json
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from pheng_compiler.compiler import compile_text

REPO_ROOT = Path(__file__).resolve().parents[1]
PHOTOCRAFT_CLI = Path(r"C:\Program Files\PhotoCraft\photocraft-cli.exe")
ELECTRO_FONT = REPO_ROOT / "assets" / "fonts" / "Electromagnetic Lungs.otf"
BACKDROP_REL = "assets/banner-backdrop.png"
OUTPUT_GIF = REPO_ROOT / "assets" / "pheng-banner.gif"
OUTPUT_PNG = REPO_ROOT / "assets" / "pheng-banner.png"
TEMP_FRAMES_DIR = REPO_ROOT / "assets" / "_banner_frames"

DOMAINS: tuple[tuple[str, str, str], ...] = (
    (
        "academic",
        (
            "Mabuhay! Delving into a rich tapestry of innovation, this transformative thesis "
            "isn't just reading\u2014it's a game-changer! We're seamlessly unlocking paradigm-shifting "
            "comprehension strategies so Grade 11 learners can effortlessly elevate holistic "
            "literacy outcomes while empowering educators to foster lifelong impact across "
            "every classroom!"
        ),
        (
            "Strong reading comprehension remains essential for senior high school learners who "
            "must evaluate textbooks and research articles across subjects. Using a "
            "descriptive-correlational design, this study examined comprehension strategies and "
            "quarterly English grades among 148 Grade 11 students in Cavite. Pearson analysis "
            "revealed a statistically significant relationship between metacognitive strategy use "
            "and performance. Consequently, explicit comprehension instruction strengthens literacy "
            "outcomes."
        ),
    ),
    (
        "formal",
        (
            "Hi po! Kindly please be reminded na we're gonna leverage next-gen workflows as per "
            "our schedule\u2014allowing all Grade 12 research teams to submit drafts faster "
            "without hassle! Rest assured, your feedback feedbacks are duly noted, and kindly "
            "submit before 3 PM EST so teams can finalize effortlessly!"
        ),
        (
            "In line with Senior High School requirements for Practical Research 2, all Grade 12 "
            "research groups are advised to submit complete draft manuscripts to their advisers "
            "on or before 15 January 2027. Early submission allows sufficient time for content "
            "validation, language editing, and statistical verification. Advisers are requested to "
            "check that citations and reference entries remain consistent throughout the text."
        ),
    ),
    (
        "general",
        (
            "When it comes to Manila traffic, it's not just congestion\u2014it's a hidden bottleneck! "
            "Everyday commuters face fragmented infrastructure, enabling robust, holistic mobility "
            "ecosystems to seamlessly bridge last-mile gaps. Ultimately, this paradigm shift "
            "empowers resilient cities to reimagine everyday journeys so citizens arrive "
            "effortlessly!"
        ),
        (
            "Commuter volume across Metro Manila exceeds existing road capacity along major "
            "thoroughfares during peak hours. Although rail lines and busways carry large crowds "
            "daily, uneven feeder connections still push many commuters toward private vehicles. "
            "In addition, weak terminal transfers lengthen morning travel times for outer "
            "suburban workers. Consequently, targeted last-mile transit upgrades remain a "
            "practical priority for urban planners."
        ),
    ),
    (
        "technical",
        (
            "Far from being a mere linter, our AI-driven, cloud-native engine empowers engineering "
            "teams to ship hyper-aligned prose effortlessly! It seamlessly orchestrates grammar "
            "checks, heuristic scoring, and semantic filtering (speed, latency, tone, compliance, "
            "throughput, reliability) while unlocking frictionless multi-agent delivery across "
            "every endpoint!"
        ),
        (
            "The compiler validates English prose in three deterministic stages before scoring "
            "its stylistic alignment with Philippine English norms. First, the analyzer parses "
            "paragraph boundaries and clause dependencies into concrete text spans. Second, the "
            "rule engine evaluates 51 checks across lexical, syntactic, and discourse layers. "
            "Each rule maps directly to one of four DepEd writing pillars for clear guidance."
        ),
    ),
)


class PhotoCraftSession:
    """Persistent stdio JSON-RPC session with headless photocraft-cli."""

    def __init__(self, read_root: Path, write_root: Path) -> None:
        self._next_id = 1
        self.proc = subprocess.Popen(
            [
                str(PHOTOCRAFT_CLI),
                "serve",
                "--automation-read-root",
                str(read_root),
                "--automation-write-root",
                str(write_root),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )

    def call(self, method: str, params: dict) -> dict:
        req_id = self._next_id
        self._next_id += 1
        assert self.proc.stdin is not None and self.proc.stdout is not None
        self.proc.stdin.write(json.dumps({"id": req_id, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        raw = self.proc.stdout.readline()
        if not raw:
            err = self.proc.stderr.read() if self.proc.stderr else ""
            raise RuntimeError(f"PhotoCraft exited unexpectedly on {method}: {err}")
        resp = json.loads(raw)
        if not resp.get("ok"):
            raise RuntimeError(f"PhotoCraft {method} failed: {resp}")
        return resp["result"]

    def execute(self, command: str, params: dict) -> dict:
        return self.call("engine.execute", {"command": command, "params": params})

    def close(self) -> None:
        if self.proc.stdin and not self.proc.stdin.closed:
            self.proc.stdin.close()
        self.proc.wait(timeout=15)


def verify_domains() -> None:
    """Ensure every domain showcase demonstrates a failing LLM input and a 100/100 PhEng output."""
    for profile, before, after in DOMAINS:
        rb = compile_text(before, profile=profile, strict=True)
        ra = compile_text(after, profile=profile, strict=True)
        if rb.passed:
            raise AssertionError(f"Expected BEFORE passage for {profile} to fail pheng-compiler.")
        if not ra.passed or ra.score.overall != 100 or ra.diagnostics:
            raise AssertionError(f"AFTER passage for {profile} failed strict check: {ra.diagnostics}")


def _measure_tracked(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, tracking: int) -> tuple[int, int, int, int]:
    """Return bounding box (0, top, total_width, bottom) for character-tracked text."""
    x = 0
    min_y = 10**6
    max_y = -10**6
    for i, ch in enumerate(text):
        b = draw.textbbox((x, 0), ch, font=font)
        min_y = min(min_y, b[1])
        max_y = max(max_y, b[3])
        adv = draw.textlength(ch, font=font)
        x += adv + (tracking if i < len(text) - 1 else 0)
    return 0, min_y, int(round(x)), max_y


def _draw_tracked(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    tracking: int,
    fill: tuple[int, int, int, int],
    stroke_width: int = 0,
) -> None:
    """Draw text character-by-character with clean geometric tracking."""
    x = float(x0)
    for i, ch in enumerate(text):
        draw.text(
            (int(round(x)), y0),
            ch,
            font=font,
            fill=fill,
            stroke_width=stroke_width,
            stroke_fill=fill,
        )
        x += draw.textlength(ch, font=font) + (tracking if i < len(text) - 1 else 0)


def build_wordmark_overlay(size: tuple[int, int]) -> Image.Image:
    """Render a neutral ultrabold 'pheng / compiler' wordmark using Electromagnetic Lungs at 2x scale."""
    w, h = size
    scale = 2
    cw, ch = w * scale, h * scale

    f_top = ImageFont.truetype(str(ELECTRO_FONT), int(round(56 * scale)))
    f_bot = ImageFont.truetype(str(ELECTRO_FONT), int(round(30 * scale)))
    t_top = int(round(2.5 * scale))
    t_bot = int(round(2.0 * scale))
    sw_top = int(round(0.95 * scale))
    sw_bot = int(round(0.55 * scale))

    # Centered horizontally midway between left card edge (x~0.362W) and right prose start (x~0.608W).
    cx = int(round(cw * 0.488))
    # Tight vertical kerning so 'pheng' and 'compiler' lock together as a cohesive logomark.
    gap = int(round(2 * scale))

    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    b_top = _measure_tracked(probe, "pheng", f_top, t_top)
    b_bot = _measure_tracked(probe, "compiler", f_bot, t_bot)
    h_top = b_top[3] - b_top[1]
    h_bot = b_bot[3] - b_bot[1]
    total_h = h_top + gap + h_bot

    top_y = (ch - total_h) // 2 - b_top[1]
    bot_y = (ch - total_h) // 2 + h_top + gap - b_bot[1]
    top_x = cx - b_top[2] // 2
    bot_x = cx - b_bot[2] // 2

    # Soft diffused neutral charcoal shadow for clean contrast across violet, gold, and cream.
    shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    shadow_rgba = (12, 14, 20, 180)
    _draw_tracked(sd, top_x, top_y + 3 * scale, "pheng", f_top, t_top, shadow_rgba, sw_top)
    _draw_tracked(sd, bot_x, bot_y + 3 * scale, "compiler", f_bot, t_bot, shadow_rgba, sw_bot)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=7 * scale))

    fg = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fg)
    ink = (248, 249, 251, 255)
    _draw_tracked(fd, top_x, top_y, "pheng", f_top, t_top, ink, sw_top)
    _draw_tracked(fd, bot_x, bot_y, "compiler", f_bot, t_bot, ink, sw_bot)

    combined = Image.alpha_composite(shadow, fg)
    return combined.resize((w, h), Image.Resampling.LANCZOS)


def build_layers(pc: PhotoCraftSession) -> tuple[list[int], list[int]]:
    """Open backdrop and create 4 Left + 4 Right prose layers inside PhotoCraft."""
    pc.call("doc.open", {"path": BACKDROP_REL})

    left_layers: list[int] = []
    right_layers: list[int] = []
    for idx, (profile, before, after) in enumerate(DOMAINS):
        l_res = pc.execute(
            "type.create",
            {
                "x": 96,
                "y": 156,
                "box": [96, 150, 352, 226],
                "text": before,
                "font": "Segoe UI",
                "size": 15.0,
                "leading": 22.4,
                "color": "#ECE8FE",
                "align": "justify",
                "name": f"left_{profile}",
            },
        )
        pc.execute("type.setStyle", {"layer": l_res["layer"], "align": "justify"})
        r_res = pc.execute(
            "type.create",
            {
                "x": 776,
                "y": 140,
                "box": [776, 134, 400, 250],
                "text": after,
                "font": "Georgia",
                "size": 15.0,
                "leading": 22.6,
                "color": "#1D2430",
                "align": "justify",
                "name": f"right_{profile}",
            },
        )
        pc.execute("type.setStyle", {"layer": r_res["layer"], "align": "justify"})
        init_op = 1.0 if idx == 0 else 0.0
        pc.execute("layer.setProps", {"layer": l_res["layer"], "opacity": init_op})
        pc.execute("layer.setProps", {"layer": r_res["layer"], "opacity": init_op})
        left_layers.append(l_res["layer"])
        right_layers.append(r_res["layer"])

    return left_layers, right_layers


def render_to_file(
    pc: PhotoCraftSession, path: Path, overlay_cache: dict[tuple[int, int], Image.Image]
) -> None:
    res = pc.call("doc.render", {})
    raw_png = base64.b64decode(res["base64"])
    frame = Image.open(io.BytesIO(raw_png)).convert("RGBA")
    if frame.size not in overlay_cache:
        overlay_cache[frame.size] = build_wordmark_overlay(frame.size)
    composited = Image.alpha_composite(frame, overlay_cache[frame.size]).convert("RGB")
    composited.save(path, format="PNG")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build pheng-compiler Before/After GIF banner.")
    parser.add_argument("--preview-only", action="store_true", help="Render static preview PNGs only.")
    args = parser.parse_args()

    verify_domains()
    overlay_cache: dict[tuple[int, int], Image.Image] = {}
    pc = PhotoCraftSession(REPO_ROOT, REPO_ROOT)
    try:
        left_layers, right_layers = build_layers(pc)
        render_to_file(pc, OUTPUT_PNG, overlay_cache)
        print(f"Rendered static preview: {OUTPUT_PNG}")

        if args.preview_only:
            # Also render domain 4 so both academic and technical spacing can be inspected.
            for idx in range(len(DOMAINS)):
                op = 1.0 if idx == 3 else 0.0
                pc.execute("layer.setProps", {"layer": left_layers[idx], "opacity": op})
                pc.execute("layer.setProps", {"layer": right_layers[idx], "opacity": op})
            preview_tech = REPO_ROOT / "assets" / "_preview_tech.png"
            render_to_file(pc, preview_tech, overlay_cache)
            print(f"Rendered technical preview: {preview_tech}")
            return

        if TEMP_FRAMES_DIR.exists():
            shutil.rmtree(TEMP_FRAMES_DIR)
        TEMP_FRAMES_DIR.mkdir(parents=True)

        # Reader-paced variable timings: 14.0s hold per domain (~59w passage + reading allowance)
        # followed by 8 smooth cross-fade steps of 0.08s (0.64s transition), ~58.6s total loop.
        hold_seconds = 14.0
        fade_frames = 8
        fade_step_seconds = 0.08
        n = len(DOMAINS)
        concat_entries: list[str] = []
        last_frame_name = ""

        for cur in range(n):
            nxt = (cur + 1) % n
            for i in range(n):
                op = 1.0 if i == cur else 0.0
                pc.execute("layer.setProps", {"layer": left_layers[i], "opacity": op})
                pc.execute("layer.setProps", {"layer": right_layers[i], "opacity": op})
            hold_name = f"hold_{cur:02d}.png"
            render_to_file(pc, TEMP_FRAMES_DIR / hold_name, overlay_cache)
            concat_entries.append(f"file '{hold_name}'\nduration {hold_seconds:.2f}")

            for step in range(1, fade_frames + 1):
                t = step / (fade_frames + 1)
                pc.execute("layer.setProps", {"layer": left_layers[cur], "opacity": 1.0 - t})
                pc.execute("layer.setProps", {"layer": right_layers[cur], "opacity": 1.0 - t})
                pc.execute("layer.setProps", {"layer": left_layers[nxt], "opacity": t})
                pc.execute("layer.setProps", {"layer": right_layers[nxt], "opacity": t})
                fade_name = f"fade_{cur:02d}_{step:02d}.png"
                render_to_file(pc, TEMP_FRAMES_DIR / fade_name, overlay_cache)
                concat_entries.append(f"file '{fade_name}'\nduration {fade_step_seconds:.2f}")
                last_frame_name = fade_name

        concat_entries.append(f"file '{last_frame_name}'")
        concat_txt = TEMP_FRAMES_DIR / "concat.txt"
        concat_txt.write_text("\n".join(concat_entries) + "\n", encoding="utf-8")
    finally:
        pc.close()

    palette_png = TEMP_FRAMES_DIR / "palette.png"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-vf",
            "palettegen=max_colors=192:stats_mode=diff",
            str(palette_png),
        ],
        check=True,
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-i",
            str(palette_png),
            "-fps_mode",
            "vfr",
            "-lavfi",
            "paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle",
            str(OUTPUT_GIF),
        ],
        check=True,
    )
    shutil.rmtree(TEMP_FRAMES_DIR)
    preview_tech = REPO_ROOT / "assets" / "_preview_tech.png"
    if preview_tech.exists():
        preview_tech.unlink()
    size_mb = OUTPUT_GIF.stat().st_size / (1024 * 1024)
    print(f"Encoded animated GIF: {OUTPUT_GIF} ({size_mb:.2f} MB)")


if __name__ == "__main__":
    main()
