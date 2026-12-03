#!/usr/bin/env python3
# ARKANSYS PTY LTD (ACN 701 650 795) — ARKANSYS Sci-Fi Prop Forge v1.1 — Procedural 3D Asset & Style-Matched Generator
import math, random, sys, time
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageDraw, ImageTk


def clamp(v): return max(0, min(255, int(v)))
def shade(rgb, f): return tuple(clamp(c * f) for c in rgb)
def hex_to_rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def extract_style(path):
    im = Image.open(path).convert("RGB").resize((96, 96))
    px = list(im.getdata())
    r, g, b = [sum(p[i] for p in px) // len(px) for i in range(3)]
    lums = [0.299*p[0] + 0.587*p[1] + 0.114*p[2] for p in px]
    return f"#{r:02x}{g:02x}{b:02x}", round(min(1.0, max(0.35, (max(lums) - min(lums)) / 210.0)), 2)

def draw_struct_a(draw, cx, cy, w, h, base, s):
    col_hi, col_lo = shade(base, 1.28), shade(base, 0.35)
    for k in range(3):
        ox, bh = int((w * 0.42 + k * 7) * s), int(h * 0.45 * s)
        draw.line([(cx - ox - int(5*s), cy - bh), (cx - ox, cy - bh), (cx - ox, cy + bh), (cx - ox - int(5*s), cy + bh)], fill=col_lo, width=max(1, int(2*s)))
        draw.line([(cx + ox + int(5*s), cy - bh), (cx + ox, cy - bh), (cx + ox, cy + bh), (cx + ox + int(5*s), cy + bh)], fill=col_lo, width=max(1, int(2*s)))
    aw, ah = int(w * 0.32 * s), int(h * 0.38 * s)
    draw.line([(cx - aw, cy + ah), (cx, cy - ah), (cx + aw, cy + ah)], fill=col_hi, width=max(2, int(3*s)))
    draw.line([(cx - aw//2, cy + int(4*s)), (cx + aw//2, cy + int(4*s))], fill=col_hi, width=max(2, int(2*s)))

def draw_iso_crate(draw, cx, cy, s, base, bevel, rng, hazard, leds, seed, large=True):
    w, h, d = int((175 if large else 112) * s), int((96 if large else 62) * s), int((145 if large else 88) * s)
    cy += int((25 if large else 10) * s)
    top = [(cx, cy - d - h//2), (cx + w, cy - d), (cx, cy - d + h//2), (cx - w, cy - d)]
    left = [(cx - w, cy - d), (cx, cy - d + h//2), (cx, cy + h//2), (cx - w, cy)]
    right = [(cx, cy - d + h//2), (cx + w, cy - d), (cx + w, cy), (cx, cy + h//2)]
    for fx, fy in ((cx - w//2, cy + h//4 + int(6*s)), (cx + w//2, cy + h//4 + int(6*s))):
        draw.ellipse([fx - int(18*s), fy - int(8*s), fx + int(18*s), fy + int(8*s)], fill=shade(base, 0.32))
    draw.polygon(top, fill=shade(base, 1.0 + 0.25*bevel), outline=shade(base, 0.32))
    draw.polygon(left, fill=shade(base, 0.85), outline=shade(base, 0.32))
    draw.polygon(right, fill=shade(base, 0.60 - 0.14*bevel), outline=shade(base, 0.32))
    sw, sh = int(w * 0.58), int(h * 0.58)
    draw.polygon([(cx, cy - d - sh//2), (cx + sw, cy - d), (cx, cy - d + sh//2), (cx - sw, cy - d)], fill=shade(base, 0.72), outline=shade(base, 1.25))
    for side, f in ((left, 0.72), (right, 0.48)):
        ix, iy = sum(p[0] for p in side) // 4, sum(p[1] for p in side) // 4
        rw, rh = int((42 if large else 24) * s), int((34 if large else 20) * s)
        draw.rectangle([ix - rw, iy - rh, ix + rw, iy + rh], fill=shade(base, f), outline=shade(base, 1.15))
    draw.text((cx - w + int(16*s), cy - int(26*s)), f"ARK-{seed%10000:04d}-{'C' if large else 'S'}{rng.randint(1,9)}", fill=shade(base, 1.35))
    if hazard:
        steps = 4 if large else 2
        for i in range(-steps, steps):
            x0 = cx - w + int((i + steps + 1) * 16 * s)
            if x0 < cx - int(14*s):
                draw.polygon([(x0, cy - int(12*s)), (x0 + int(9*s), cy - int(7*s)), (x0 + int(9*s), cy), (x0, cy - int(5*s))], fill=(230, 185, 25))
    if leds:
        draw.ellipse([cx - int(20*s), cy - d + int(16*s), cx - int(10*s), cy - d + int(26*s)], fill=rng.choice([(0, 235, 195), (255, 130, 30), (80, 190, 255)]))

def draw_bollard(draw, cx, cy, s, base, bevel, rng, hazard, leds):
    bw, bh, pw, ph = int(98 * s), int(34 * s), int(56 * s), int(215 * s)
    draw.ellipse([cx - bw, cy + int(50*s), cx + bw, cy + int(50*s) + bh], fill=shade(base, 0.48), outline=shade(base, 0.25))
    draw.rectangle([cx - bw, cy + int(36*s), cx + bw, cy + int(50*s) + bh//2], fill=shade(base, 0.68))
    draw.ellipse([cx - bw, cy + int(22*s), cx + bw, cy + int(22*s) + bh], fill=shade(base, 1.05), outline=shade(base, 0.35))
    for i in range(-pw, pw):
        draw.line([(cx + i, cy - ph + int(45*s)), (cx + i, cy + int(36*s))], fill=shade(base, 0.55 + 0.65 * math.sin(((i + pw) / (2 * pw)) * math.pi) * bevel))
    draw.ellipse([cx - pw, cy - ph + int(32*s), cx + pw, cy - ph + int(58*s)], fill=shade(base, 1.25), outline=shade(base, 0.35))
    draw.rectangle([cx - int(36*s), cy - int(115*s), cx + int(36*s), cy - int(38*s)], fill=shade(base, 0.42), outline=shade(base, 1.15))
    draw_struct_a(draw, cx, cy - int(76*s), 44, 68, base, s)
    if hazard: draw.rectangle([cx - pw, cy - int(22*s), cx + pw, cy - int(4*s)], fill=(230, 185, 25))
    if leds: draw.rectangle([cx - pw + 2, cy - ph + int(68*s), cx + pw - 2, cy - ph + int(78*s)], fill=rng.choice([(0, 235, 195), (255, 95, 45), (80, 190, 255)]))

def draw_railing(draw, cx, cy, s, base, bevel, rng, hazard, leds):
    span, h = int(235 * s), int(155 * s)
    for y_off, thick in [(-h, 14), (-h//2, 10), (int(28*s), 22)]:
        draw.rectangle([cx - span, cy + y_off, cx + span, cy + y_off + int(thick * s)], fill=shade(base, 0.95 + 0.15*bevel), outline=shade(base, 0.3))
    draw.rectangle([cx - int(58*s), cy - h + int(14*s), cx + int(58*s), cy + int(28*s)], fill=shade(base, 0.55), outline=shade(base, 0.3))
    draw_struct_a(draw, cx, cy - int(62*s), 68, 120, base, s)
    if hazard:
        for x in range(cx - span + 10, cx + span - 20, int(36*s)):
            draw.polygon([(x, cy + int(28*s)), (x + int(18*s), cy + int(28*s)), (x + int(10*s), cy + int(50*s)), (x - int(8*s), cy + int(50*s))], fill=(230, 185, 25))
    for sx in (cx - span + int(24*s), cx + span - int(24*s)):
        draw.rectangle([sx - int(14*s), cy - h - int(8*s), sx + int(14*s), cy + int(55*s)], fill=shade(base, 0.78), outline=shade(base, 0.3))
        draw.rectangle([sx - int(28*s), cy + int(48*s), sx + int(28*s), cy + int(62*s)], fill=shade(base, 0.55), outline=shade(base, 0.25))
        if leds: draw.ellipse([sx - int(5*s), cy - h + int(4*s), sx + int(5*s), cy - h + int(14*s)], fill=(0, 235, 195))

def draw_equipment(draw, cx, cy, s, base, bevel, rng, hazard, leds):
    bw, bh = int(175 * s), int(125 * s)
    draw.rectangle([cx - bw, cy - bh//2, cx + bw, cy + bh//2 + int(35*s)], fill=shade(base, 0.75), outline=shade(base, 0.3), width=2)
    draw.polygon([(cx - bw, cy - bh//2), (cx - bw + int(45*s), cy - bh//2 - int(38*s)), (cx + bw + int(45*s), cy - bh//2 - int(38*s)), (cx + bw, cy - bh//2)], fill=shade(base, 1.15), outline=shade(base, 0.3))
    draw.polygon([(cx + bw, cy - bh//2), (cx + bw + int(45*s), cy - bh//2 - int(38*s)), (cx + bw + int(45*s), cy + bh//2 - int(3*s)), (cx + bw, cy + bh//2 + int(35*s))], fill=shade(base, 0.52), outline=shade(base, 0.3))
    for i in range(5):
        vy = cy - int(32*s) + i * int(16*s)
        draw.rectangle([cx - bw + int(24*s), vy, cx - int(20*s), vy + int(8*s)], fill=shade(base, 0.32))
    draw.rectangle([cx + int(15*s), cy - int(40*s), cx + int(125*s), cy + int(45*s)], fill=shade(base, 0.58), outline=shade(base, 1.25))
    draw_struct_a(draw, cx + int(70*s), cy + int(4*s), 64, 72, base, s)
    if hazard: draw.rectangle([cx - bw, cy + bh//2 + int(18*s), cx + bw, cy + bh//2 + int(35*s)], fill=(230, 185, 25))
    if leds:
        for idx in range(3):
            lx = cx + int(32*s) + idx * int(26*s)
            draw.ellipse([lx, cy - int(22*s), lx + int(12*s), cy - int(10*s)], fill=(0, 235, 195) if idx < 2 else (255, 140, 30))

def generate_prop(seed=42, color_hex="#6c7a89", prop_type="Big Cargo Crate (3D)", bevel=0.75, scale=1.0, hazard=True, leds=True, mult=1):
    rng, w, h = random.Random(seed), 768 * mult, 768 * mult
    im = Image.new("RGBA", (w, h), (18, 22, 28, 255))
    draw = ImageDraw.Draw(im)
    base, cx, cy, s = hex_to_rgb(color_hex), w // 2, h // 2 + int(20 * mult), scale * mult
    for gx in range(0, w, 48 * mult): draw.line([(gx, 0), (gx, h)], fill=(28, 34, 42, 255))
    for gy in range(0, h, 48 * mult): draw.line([(0, gy), (w, gy)], fill=(28, 34, 42, 255))
    if "Big" in prop_type: draw_iso_crate(draw, cx, cy, s, base, bevel, rng, hazard, leds, seed, True)
    elif "Small" in prop_type: draw_iso_crate(draw, cx, cy, s, base, bevel, rng, hazard, leds, seed, False)
    elif "Bollard" in prop_type: draw_bollard(draw, cx, cy, s, base, bevel, rng, hazard, leds)
    elif "Railing" in prop_type: draw_railing(draw, cx, cy, s, base, bevel, rng, hazard, leds)
    else: draw_equipment(draw, cx, cy, s, base, bevel, rng, hazard, leds)
    return im

def main():
    types = ["Big Cargo Crate (3D)", "Small Supply Crate (3D)", "Security Bollard (3D)", "Industrial Railing", "Construction Rig (3D)"]
    if "--bench" in sys.argv:
        t0 = time.perf_counter()
        for pt in types: generate_prop(777, "#6c7a89", pt, 0.75, 1.0, True, True, 1)
        print(f"PROP_FORGE_BENCH_OK: 5 props rendered in {round((time.perf_counter()-t0)*1000, 2)} ms")
        return
    root = tk.Tk(); root.title("ARKANSYS Sci-Fi Prop Forge — by ARKANSYS"); root.geometry("980x680"); root.configure(bg="#12161c")
    state = {"seed": tk.IntVar(value=777), "color": tk.StringVar(value="#6c7a89"), "type": tk.StringVar(value=types[0]), "bevel": tk.DoubleVar(value=0.75), "hazard": tk.BooleanVar(value=True), "leds": tk.BooleanVar(value=True)}
    ctrl = tk.Frame(root, bg="#181e26", width=280); ctrl.pack(side="left", fill="y", padx=8, pady=8)
    lbl = tk.Label(root, bg="#12161c"); lbl.pack(side="right", expand=True)
    def render(*_):
        im = generate_prop(state["seed"].get(), state["color"].get(), state["type"].get(), state["bevel"].get(), 0.85, state["hazard"].get(), state["leds"].get(), 1)
        tk_im = ImageTk.PhotoImage(im.resize((620, 620))); lbl.configure(image=tk_im); lbl.image = tk_im
    def match_panel():
        p = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp")])
        if p: c, b = extract_style(p); state["color"].set(c); state["bevel"].set(b); render()
    def export_png(mult):
        p = filedialog.asksaveasfilename(defaultextension=".png", initialfile=f"ark_prop_{state['seed'].get()}_{mult}x.png")
        if p: generate_prop(state["seed"].get(), state["color"].get(), state["type"].get(), state["bevel"].get(), 1.0, state["hazard"].get(), state["leds"].get(), mult).save(p)
    tk.Label(ctrl, text="ARKANSYS PROP FORGE", fg="#38bdf8", bg="#181e26", font=("Sans", 12, "bold")).pack(pady=10)
    ttk.Combobox(ctrl, textvariable=state["type"], values=types, state="readonly").pack(fill="x", padx=12, pady=6)
    tk.Button(ctrl, text="Match Panel Image Style...", command=match_panel, bg="#0284c7", fg="white").pack(fill="x", padx=12, pady=6)
    tk.Button(ctrl, text="Randomize Seed", command=lambda: (state["seed"].set(random.randint(100, 99999)), render()), bg="#334155", fg="white").pack(fill="x", padx=12, pady=6)
    tk.Checkbutton(ctrl, text="Hazard Stripes", variable=state["hazard"], command=render, bg="#181e26", fg="white", selectcolor="#0f172a").pack(anchor="w", padx=12)
    tk.Checkbutton(ctrl, text="Status LEDs", variable=state["leds"], command=render, bg="#181e26", fg="white", selectcolor="#0f172a").pack(anchor="w", padx=12)
    tk.Button(ctrl, text="Export 1X PNG (768x768)", command=lambda: export_png(1), bg="#059669", fg="white").pack(fill="x", padx=12, pady=6)
    tk.Button(ctrl, text="Export 2X HD PNG (1536x1536)", command=lambda: export_png(2), bg="#047857", fg="white").pack(fill="x", padx=12, pady=6)
    state["type"].trace_add("write", render); render(); root.mainloop()

if __name__ == "__main__": main()
