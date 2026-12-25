"""Build Temp/FrogAnimations/viewer.html: every frog clip, playing at its real speed.

    python Tools/build_animation_viewer.py
"""
import base64
import html
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

from run_checks import GAME, ROOT, find_godot

OUT = ROOT / "Temp" / "FrogAnimations"
IN_GAME = {
    "idle/Idle": "Standing still: tapping to a tune",
    "idle/Step_Dance": "Flourish: step dance, after standing a while",
    "idle/Running": "Walking and running: the hop-run",
    "Jump_Start": "Jump takeoff",
    "Jump_Rise": "Rising",
    "Falling": "Falling",
    "Landing": "Landing",
    "ground/Crouch": "Crouch (hold last frame, reverse on release)",
    "ground/Slide": "Slide on all fours",
    "Long_Jump_Start": "Long jump takeoff",
    "Long_Jump_Rise": "Long jump rising",
    "Long_Falling": "Long jump falling",
    "action/Tongue_Shot": "Tongue shot (upper body only; the game aims it)",
    "swing/Pull_Brake": "Tongue pull: heels out (the game leans him back)",
    "swing/Pull_Bolt": "Tongue pull: running the other way",
    "swing/Pull_Tug": "Tongue pull: heaving (the game puts his hands on the tongue)",
    "swing/Kick_Behind": "Swing: kicking, coming down (the game mixes these three)",
    "swing/Kick_Under": "Swing: kicking, at the bottom",
    "swing/Kick_Ahead": "Swing: kicking, going up",
    "swing/Struggle_Reach": "Swing: grabbing (the game puts his hands on the tongue)",
    "swing/Struggle_Look": "Swing: gulping at the drop",
    "swing/Struggle_Limp": "Swing: worn out",
    "swing/Swing_Behind": "Swing, worn out: coming down (the game mixes these three)",
    "swing/Swing_Under": "Swing: at the bottom",
    "swing/Swing_Ahead": "Swing: going up",
    "swing/Swing_Catch": "Swing: the tongue goes tight",
    "swing/Swing_Leap": "Leap off a hook",
    "action/Wall_Slide": "Wall slide",
    "action/Ledge_Hang": "Hanging from a ledge",
    "turnaround/Turnaround_Skid": "Skid when reversing direction",
    "turnaround/Side_Somersault": "Side somersault (the game adds the flip)",
    "air_dash/Air_Dash_Dive": "Air dash",
}


def card(clip, info, note):
    strip = Image.open(OUT / info["file"])
    width = strip.width // info["frames"]
    frames = [strip.crop((i * width, 0, (i + 1) * width, strip.height)) for i in range(info["frames"])]
    data = io.BytesIO()
    frames[0].save(data, "WEBP", save_all=True, append_images=frames[1:], loop=0, quality=72,
                   duration=round(1000 * info["length"] / info["frames"]))
    source = base64.b64encode(data.getvalue()).decode()
    return (f'<figure><img src="data:image/webp;base64,{source}" width="220" height="260" alt="{html.escape(clip)}">'
            f'<figcaption><b>{html.escape(clip)}</b><span>{info["length"]:.2f} s</span>'
            f'<p>{html.escape(note)}</p></figcaption></figure>')


def main():
    subprocess.run([find_godot(), "--path", str(GAME), "--script", "../Tools/render_animations.gd"],
                   check=True, timeout=240, stdout=subprocess.DEVNULL)
    index = json.loads((OUT / "index.json").read_text(encoding="utf-8"))
    missing = [c for c in IN_GAME if c not in index]
    if missing:
        sys.exit(f"Clips not found: {missing}")
    used = "".join(card(c, index[c], note) for c, note in IN_GAME.items())
    spare = "".join(card(c, i, "") for c, i in index.items() if c not in IN_GAME)
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>Frog animations</title>
<meta name="viewport" content="width=device-width"><style>
body{{margin:0;padding:24px;background:#151d23;color:#eef2f4;font:15px/1.4 system-ui,sans-serif}}
section{{display:grid;grid-template-columns:repeat(auto-fill,220px);gap:18px}}
figure{{margin:0;background:#202b33;border-radius:8px;overflow:hidden}}img{{display:block}}
figcaption{{padding:10px 12px}}span{{float:right;color:#a9b8c2}}p{{margin:4px 0 0;color:#c4d0d8}}
b{{overflow-wrap:anywhere}}h2{{margin:32px 0 12px}}</style>
<h1>Frog animations</h1><h2>Used in the game ({len(IN_GAME)})</h2><section>{used}</section>
<h2>In the model but not used ({len(index) - len(IN_GAME)})</h2><section>{spare}</section></html>"""
    target = OUT / "viewer.html"
    target.write_text(page, encoding="utf-8")
    print(f"{len(index)} clips, {target.stat().st_size / 1e6:.1f} MB: {target}")


if __name__ == "__main__":
    main()
