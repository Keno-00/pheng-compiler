"""Reproducible generator for the animated DepEd-PhEng hero banner via PhotoCraft CLI and ffmpeg."""

from __future__ import annotations

import argparse
import base64
import json
import shutil
import subprocess
from pathlib import Path

from pheng_compiler.compiler import compile_text

REPO_ROOT = Path(__file__).resolve().parents[1]
PHOTOCRAFT_CLI = Path(r"C:\Program Files\PhotoCraft\photocraft-cli.exe")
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


def build_layers(pc: PhotoCraftSession) -> tuple[list[int], list[int]]:
    """Open backdrop, draw clean centered wordmark, and create 4 Left + 4 Right prose layers."""
    pc.call("doc.open", {"path": BACKDROP_REL})

    # Center typographic logomark plate positioned midway between left glass card (x=464)
    # and right prose column (x=786), bridging the gold-cream transition threshold cleanly.
    plate = pc.execute(
        "shape.create",
        {
            "kind": "roundedRect",
            "rect": [520, 180, 220, 120],
            "radii": 14,
            "fill": "#0A1733",
            "stroke": {"width": 1.6, "color": "#D4962A", "opacity": 88, "align": "inside"},
            "name": "wordmark_plate",
        },
    )
    pc.execute("layer.setProps", {"layer": plate["layer"], "opacity": 0.94})
    pc.execute(
        "layer.layerStyle.dropShadow",
        {
            "layer": plate["layer"],
            "color": "#050918",
            "opacity": 44,
            "angle": 115,
            "distance": 6,
            "size": 18,
            "spread": 8,
        },
    )

    # Subtle hairline gold divider + minimal center diamond inside the wordmark plate.
    pc.execute(
        "shape.create",
        {
            "kind": "line",
            "from": [556, 246],
            "to": [704, 246],
            "weight": 1.4,
            "stroke": {"width": 1.4, "color": "#D4962A", "opacity": 76},
            "name": "wordmark_rule",
        },
    )
    pc.execute(
        "shape.create",
        {
            "kind": "polygon",
            "rect": [626, 242, 8, 8],
            "sides": 4,
            "fill": "#F3C14B",
            "name": "wordmark_node",
        },
    )

    # Heavy geometric display PHENG + tracked monospace compiler (sole banner label).
    pheng_txt = pc.execute(
        "type.create",
        {
            "x": 630,
            "y": 230,
            "text": "PHENG",
            "font": "Segoe UI",
            "size": 38.0,
            "color": "#F3C14B",
            "align": "center",
            "name": "wordmark_pheng",
        },
    )
    pc.execute(
        "type.setStyle",
        {
            "layer": pheng_txt["layer"],
            "font": "Bahnschrift",
            "weight": 700,
            "variations": {"wght": 700, "wdth": 100},
            "fauxBold": True,
            "tracking": 75,
            "size": 38.0,
            "color": "#F3C14B",
            "align": "center",
        },
    )
    pc.execute(
        "layer.layerStyle.dropShadow",
        {
            "layer": pheng_txt["layer"],
            "color": "#030712",
            "opacity": 55,
            "angle": 90,
            "distance": 2,
            "size": 6,
        },
    )

    comp_txt = pc.execute(
        "type.create",
        {
            "x": 630,
            "y": 274,
            "text": "compiler",
            "font": "Cascadia Mono",
            "size": 14.5,
            "color": "#F5EFE2",
            "align": "center",
            "name": "wordmark_compiler",
        },
    )
    pc.execute(
        "type.setStyle",
        {
            "layer": comp_txt["layer"],
            "font": "Cascadia Mono",
            "tracking": 310,
            "size": 14.5,
            "color": "#F5EFE2",
            "align": "center",
        },
    )

    left_layers: list[int] = []
    right_layers: list[int] = []
    for idx, (profile, before, after) in enumerate(DOMAINS):
        l_res = pc.execute(
            "type.create",
            {
                "x": 100,
                "y": 170,
                "box": [100, 164, 344, 216],
                "text": before,
                "font": "Segoe UI",
                "size": 13.4,
                "leading": 19.2,
                "color": "#ECE8FE",
                "align": "left",
                "name": f"left_{profile}",
            },
        )
        r_res = pc.execute(
            "type.create",
            {
                "x": 782,
                "y": 168,
                "box": [782, 162, 392, 218],
                "text": after,
                "font": "Georgia",
                "size": 13.5,
                "leading": 19.6,
                "color": "#1D2430",
                "align": "left",
                "name": f"right_{profile}",
            },
        )
        init_op = 1.0 if idx == 0 else 0.0
        pc.execute("layer.setProps", {"layer": l_res["layer"], "opacity": init_op})
        pc.execute("layer.setProps", {"layer": r_res["layer"], "opacity": init_op})
        left_layers.append(l_res["layer"])
        right_layers.append(r_res["layer"])

    return left_layers, right_layers


def render_to_file(pc: PhotoCraftSession, path: Path) -> None:
    res = pc.call("doc.render", {})
    path.write_bytes(base64.b64decode(res["base64"]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Build pheng-compiler Before/After GIF banner.")
    parser.add_argument("--preview-only", action="store_true", help="Render static preview PNGs only.")
    args = parser.parse_args()

    verify_domains()
    pc = PhotoCraftSession(REPO_ROOT, REPO_ROOT)
    try:
        left_layers, right_layers = build_layers(pc)
        render_to_file(pc, OUTPUT_PNG)
        print(f"Rendered static preview: {OUTPUT_PNG}")

        if args.preview_only:
            # Also render domain 4 so both academic and technical spacing can be inspected.
            for idx in range(len(DOMAINS)):
                op = 1.0 if idx == 3 else 0.0
                pc.execute("layer.setProps", {"layer": left_layers[idx], "opacity": op})
                pc.execute("layer.setProps", {"layer": right_layers[idx], "opacity": op})
            preview_tech = REPO_ROOT / "assets" / "_preview_tech.png"
            render_to_file(pc, preview_tech)
            print(f"Rendered technical preview: {preview_tech}")
            return

        if TEMP_FRAMES_DIR.exists():
            shutil.rmtree(TEMP_FRAMES_DIR)
        TEMP_FRAMES_DIR.mkdir(parents=True)

        # 12 fps: hold 36 frames (3.0s) per domain + 8 frames (0.67s) smooth cross-fade = 176 frames (~14.7s)
        hold_frames = 36
        fade_frames = 8
        frame_idx = 0
        n = len(DOMAINS)

        for cur in range(n):
            nxt = (cur + 1) % n
            for i in range(n):
                op = 1.0 if i == cur else 0.0
                pc.execute("layer.setProps", {"layer": left_layers[i], "opacity": op})
                pc.execute("layer.setProps", {"layer": right_layers[i], "opacity": op})
            hold_png = TEMP_FRAMES_DIR / f"frame_{frame_idx:04d}.png"
            render_to_file(pc, hold_png)
            frame_idx += 1
            for _ in range(1, hold_frames):
                shutil.copy2(hold_png, TEMP_FRAMES_DIR / f"frame_{frame_idx:04d}.png")
                frame_idx += 1

            for step in range(1, fade_frames + 1):
                t = step / (fade_frames + 1)
                pc.execute("layer.setProps", {"layer": left_layers[cur], "opacity": 1.0 - t})
                pc.execute("layer.setProps", {"layer": right_layers[cur], "opacity": 1.0 - t})
                pc.execute("layer.setProps", {"layer": left_layers[nxt], "opacity": t})
                pc.execute("layer.setProps", {"layer": right_layers[nxt], "opacity": t})
                render_to_file(pc, TEMP_FRAMES_DIR / f"frame_{frame_idx:04d}.png")
                frame_idx += 1
    finally:
        pc.close()

    palette_png = TEMP_FRAMES_DIR / "palette.png"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-framerate",
            "12",
            "-i",
            str(TEMP_FRAMES_DIR / "frame_%04d.png"),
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
            "-framerate",
            "12",
            "-i",
            str(TEMP_FRAMES_DIR / "frame_%04d.png"),
            "-i",
            str(palette_png),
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
