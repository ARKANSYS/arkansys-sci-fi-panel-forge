#!/usr/bin/env python3
# ARKANSYS PTY LTD (ACN 701 650 795) // CORPORATE TRUSTEE FOR THE ARKANSYS FAMILY TRUST
# ARKANSYS Panel Forge v2.0 — Procedural Sci-Fi Hull & Polygon Texture Generator
import math, random, sys, time
import tkinter as tk
from tkinter import colorchooser, filedialog, ttk
from PIL import Image, ImageDraw, ImageFilter, ImageStat, ImageTk

SHAPES = ("Wall (16:9)", "Door (Tall)", "Triangle (3)", "Square (4)", "Pentagon (5)", "Hexagon (6)", "Heptagon (7)", "Octagon (8)", "Nonagon (9)", "Decagon (10)", "Hendecagon (11)", "Dodecagon (12)")

def shade(hex_color, percent):
    hex_color = hex_color.lstrip("#")
    r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    amt = int(2.55 * percent)
    return (max(0, min(255, r + amt)), max(0, min(255, g + amt)), max(0, min(255, b + amt)))

def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)

def scan_reference_image(path):
    with Image.open(path) as orig:
        w, h = orig.size
        img = orig.convert("RGB").resize((200, 200))
    r, g, b = (int(c) for c in ImageStat.Stat(img).mean)
    gray = img.convert("L")
    bevel = max(0.35, min(1.0, ImageStat.Stat(gray).stddev.__getitem__(0) / 65.0))
    density = max(0.25, min(0.95, ImageStat.Stat(gray.filter(ImageFilter.FIND_EDGES)).mean.__getitem__(0) / 45.0))
    shape = "Door (Tall)" if h > w * 1.15 else "Wall (16:9)"
    return rgb_to_hex((r, g, b)), round(bevel * 100), round(density * 100), shape

def draw_beveled_plate(draw, x, y, w, h, base_hex, bevel, rivets=True):
    x1, y1, x2, y2 = int(x), int(y), int(x + w), int(y + h)
    if x2 - x1 <= 6 or y2 - y1 <= 6: return
    recess, light, dark, fill = shade(base_hex, -65*bevel), shade(base_hex, 28*bevel), shade(base_hex, -42*bevel), shade(base_hex, 0)
    draw.rectangle((x1, y1, x2, y2), fill=recess)
    px1, py1, px2, py2 = x1 + 3, y1 + 3, x2 - 3, y2 - 3
    draw.rectangle((px1, py1, px2, py2), fill=fill)
    draw.line(((px1, py2), (px1, py1), (px2, py1)), fill=light, width=2)
    draw.line(((px2, py1), (px2, py2), (px1, py2)), fill=dark, width=2)
    if rivets and (px2 - px1) > 35 and (py2 - py1) > 35:
        for rx, ry in ((px1+8, py1+8), (px2-8, py1+8), (px1+8, py2-8), (px2-8, py2-8)):
            draw.ellipse((rx-2, ry-2, rx+2, ry+2), fill=recess)

def draw_vents(draw, x, y, count, w, h, base_hex, bevel):
    recess, edge = shade(base_hex, -70*bevel), shade(base_hex, 25*bevel)
    for i in range(count):
        vx = x + i * (w + 6)
        draw.polygon(((vx, y), (vx+w, y), (vx+w+10, y+h), (vx+10, y+h)), fill=recess, outline=edge)

def draw_dots(draw, x, y, cols, rows, base_hex, bevel):
    recess = shade(base_hex, -75*bevel)
    for r in range(rows):
        for c in range(cols):
            cx, cy = x + c * 9, y + r * 9
            draw.ellipse((cx-2, cy-2, cx+2, cy+2), fill=recess)

def draw_hazard_stripes(draw, x, y, w, h):
    x1, y1, x2, y2 = int(x), int(y), int(x + w), int(y + h)
    if x2 - x1 < 20 or y2 - y1 < 8: return
    draw.rectangle((x1, y1, x2, y2), fill=(210, 160, 30), outline=(20, 20, 24))
    step = 14
    for sx in range(x1 - (y2 - y1), x2, step * 2):
        p1, p2 = max(x1, sx + (y2 - y1)), min(x2, sx + step + (y2 - y1))
        p3, p4 = min(x2, sx + step), max(x1, sx)
        if p2 > p1 and p3 > p4: draw.polygon(((p4, y2), (p3, y2), (p2, y1), (p1, y1)), fill=(28, 28, 32))

def draw_status_leds(draw, x, y, count, rng):
    pal = ((60, 240, 130), (255, 75, 65), (70, 190, 255), (255, 195, 50))
    for i in range(count):
        lx, ly = int(x + i * 14), int(y); col = rng.choice(pal)
        draw.rectangle((lx-4, ly-4, lx+8, ly+8), fill=(22, 22, 26))
        draw.ellipse((lx-3, ly-3, lx+7, ly+7), fill=(col.__getitem__(0)//3, col.__getitem__(1)//3, col.__getitem__(2)//3))
        draw.ellipse((lx-1, ly-1, lx+5, ly+5), fill=col)

def draw_serial_decal(draw, x, y, base_hex, bevel, rng):
    code = f"SEC-{rng.randint(10, 99)} // {rng.choice(('HULL', 'CORE', 'VENT', 'AUX'))}-{rng.randint(100, 999)}"
    draw.text((int(x), int(y)), code, fill=shade(base_hex, -55*bevel))

def get_shape_dimensions(shape_name, scale=1.0):
    if shape_name == "Wall (16:9)": return int(1024 * scale), int(576 * scale)
    if shape_name == "Door (Tall)": return int(540 * scale), int(920 * scale)
    return int(760 * scale), int(760 * scale)

def build_polygon_points(shape_name, w, h, inset=0):
    cx, cy = w / 2.0, h / 2.0; rx, ry = (w / 2.0) - inset, (h / 2.0) - inset
    smap = {"Triangle (3)":3,"Square (4)":4,"Pentagon (5)":5,"Hexagon (6)":6,"Heptagon (7)":7,"Octagon (8)":8,"Nonagon (9)":9,"Decagon (10)":10,"Hendecagon (11)":11,"Dodecagon (12)":12}
    if shape_name not in smap: return ((inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset))
    n = smap.get(shape_name); sa = -math.pi / 2 if n % 2 == 1 else (-math.pi / 2 + math.pi / n)
    return tuple((cx + rx * math.cos(sa + 2 * math.pi * i / n), cy + ry * math.sin(sa + 2 * math.pi * i / n)) for i in range(n))

def generate_panel(seed, base_hex, num_cols, density, bevel, show_pipes, show_truss, show_accents, shape_name, scale=1.0):
    W, H = get_shape_dimensions(shape_name, scale); rng = random.Random(seed)
    img = Image.new("RGB", (W, H), shade(base_hex, -80 * bevel)); draw = ImageDraw.Draw(img)
    is_door = shape_name == "Door (Tall)"; is_poly = shape_name not in ("Wall (16:9)", "Door (Tall)")
    pipe_h = int(68 * scale) if (show_pipes and not is_door and not is_poly) else 0
    trim_h = int(26 * scale) if not is_poly else 0; main_h = H - pipe_h - trim_h
    eff_cols = max(2, num_cols - 2) if is_door else num_cols
    weights = tuple(0.6 + rng.random() * 0.9 for _ in range(eff_cols)); total_w = sum(weights); cur_x = 0.0
    truss_col = rng.randint(1, max(1, eff_cols - 1)); truss_rect = None; max_choice = 6 if show_accents else 3
    for c in range(eff_cols):
        col_w = (weights.__getitem__(c) / total_w) * W
        if show_truss and not is_door and not is_poly and c == truss_col: truss_rect = (cur_x, col_w)
        rows = rng.randint(3, 5) if is_door else rng.randint(2, 4)
        r_weights = tuple(0.5 + rng.random() * 1.2 for _ in range(rows)); total_rw = sum(r_weights); cur_y = 0.0
        for r in range(rows):
            row_h = (r_weights.__getitem__(r) / total_rw) * main_h
            plate_hex = rgb_to_hex(shade(base_hex, int((rng.random() - 0.5) * 14)))
            draw_beveled_plate(draw, cur_x, cur_y, col_w, row_h, plate_hex, bevel, True)
            if rng.random() < density and col_w > 65 * scale and row_h > 55 * scale:
                ch = rng.randint(0, max_choice)
                if ch == 0 and col_w > 100 * scale: draw_vents(draw, cur_x+16*scale, cur_y+16*scale, min(7, int((col_w-40*scale)//(14*scale))), int(8*scale), int(22*scale), plate_hex, bevel)
                elif ch == 1: draw_dots(draw, cur_x+18*scale, cur_y+20*scale, min(5, int((col_w-30*scale)//(10*scale))), min(6, int((row_h-30*scale)//(10*scale))), plate_hex, bevel)
                elif ch == 2:
                    my = cur_y + row_h * (0.3 + rng.random() * 0.4)
                    draw.line(((cur_x+6, my), (cur_x+col_w*0.4, my), (cur_x+col_w*0.6, my-22*scale), (cur_x+col_w-6, my-22*scale)), fill=shade(plate_hex, -65*bevel), width=max(2, int(3*scale)))
                elif ch == 3 and col_w > 80 * scale and row_h > 80 * scale: draw_beveled_plate(draw, cur_x+col_w*0.2, cur_y+row_h*0.2, col_w*0.6, row_h*0.6, rgb_to_hex(shade(plate_hex, -8)), bevel, True)
                elif ch == 4 and col_w > 85 * scale: draw_hazard_stripes(draw, cur_x+12*scale, cur_y+row_h-22*scale, col_w-24*scale, 12*scale)
                elif ch == 5 and col_w > 75 * scale: draw_status_leds(draw, cur_x+16*scale, cur_y+16*scale, min(5, int((col_w-28*scale)//(15*scale))), rng)
                elif ch == 6 and col_w > 110 * scale: draw_serial_decal(draw, cur_x+14*scale, cur_y+row_h-20*scale, plate_hex, bevel, rng)
            cur_y += row_h
        cur_x += col_w
    if truss_rect:
        tx, tw = truss_rect; th = main_h + int(15 * scale)
        draw.polygon(((tx, 0), (tx+tw, 0), (tx+tw, th), (tx+tw*0.25, th), (tx, th*0.35)), fill=shade(base_hex, 8*bevel), outline=shade(base_hex, -60*bevel))
    if pipe_h > 0:
        py = main_h + int(pipe_h * 0.22); ph = int(pipe_h * 0.56); draw.rectangle((0, main_h, W, main_h + pipe_h), fill=shade(base_hex, -75*bevel))
        for i in range(ph): draw.line(((0, py+i), (W, py+i)), fill=shade(base_hex, 45*(1-abs((i/max(1,ph-1))-0.3)*2.5)*bevel))
    if trim_h > 0: draw_beveled_plate(draw, 0, H - trim_h, W, trim_h, rgb_to_hex(shade(base_hex, -10)), bevel, False)
    if is_poly:
        mask = Image.new("L", (W, H), 0); mdraw = ImageDraw.Draw(mask); outer = build_polygon_points(shape_name, W, H, int(10*scale)); mdraw.polygon(outer, fill=255)
        bg = Image.new("RGB", (W, H), (18, 18, 22)); img = Image.composite(img, bg, mask); draw = ImageDraw.Draw(img)
        draw.polygon(outer, outline=shade(base_hex, 32*bevel), width=max(2, int(4*scale)))
        draw.polygon(build_polygon_points(shape_name, W, H, int(24*scale)), outline=shade(base_hex, -55*bevel), width=max(2, int(3*scale)))
    return img

class PanelApp:
    def __init__(self, root):
        self.root = root; self.root.title("ARKANSYS Panel Forge — by ARKANSYS")
        self.root.configure(bg="#1b1b22"); self.seed = random.randint(0, 999999); self.base_hex = "#8c7585"; self.current_img = None
        ctrl = tk.Frame(root, bg="#1b1b22", padx=14, pady=12); ctrl.pack(side=tk.LEFT, fill=tk.Y)
        tk.Button(ctrl, text="RANDOMIZE PANEL", bg="#6c4f82", fg="white", font=("Sans", 10, "bold"), command=self.randomize).pack(fill=tk.X, pady=3)
        tk.Button(ctrl, text="MATCH REFERENCE PHOTO", bg="#2a5c6b", fg="white", command=self.import_ref).pack(fill=tk.X, pady=3)
        tk.Button(ctrl, text="PICK HULL TINT", bg="#2c2c38", fg="white", command=self.pick_color).pack(fill=tk.X, pady=3)
        tk.Label(ctrl, text="Panel Geometry / Shape", bg="#1b1b22", fg="#9a9aa8").pack(anchor="w", pady=(6, 0))
        self.shape_var = tk.StringVar(value="Wall (16:9)")
        cb = ttk.Combobox(ctrl, textvariable=self.shape_var, values=SHAPES, state="readonly"); cb.pack(fill=tk.X); cb.bind("<<ComboboxSelected>>", lambda _: self.render())
        self.cols = self._slider(ctrl, "Panel Columns", 3, 8, 5)
        self.density = self._slider(ctrl, "Greeble Density %", 10, 100, 65)
        self.bevel = self._slider(ctrl, "Bevel Contrast %", 20, 100, 70)
        self.pipes = tk.BooleanVar(value=True); self.truss = tk.BooleanVar(value=True); self.accents = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl, text="Bottom Conduit Pipes", variable=self.pipes, bg="#1b1b22", fg="#e0e0e8", selectcolor="#2c2c38", command=self.render).pack(anchor="w", pady=1)
        tk.Checkbutton(ctrl, text="Structural Angled Truss", variable=self.truss, bg="#1b1b22", fg="#e0e0e8", selectcolor="#2c2c38", command=self.render).pack(anchor="w", pady=1)
        tk.Checkbutton(ctrl, text="Hazard Stripes, LEDs & Decals", variable=self.accents, bg="#1b1b22", fg="#e0e0e8", selectcolor="#2c2c38", command=self.render).pack(anchor="w", pady=1)
        tk.Button(ctrl, text="EXPORT PNG (1X)", bg="#2c2c38", fg="white", command=lambda: self.export(1.0)).pack(fill=tk.X, pady=(10, 2))
        tk.Button(ctrl, text="EXPORT 2X HD PNG", bg="#1f4e3d", fg="white", command=lambda: self.export(2.0)).pack(fill=tk.X, pady=2)
        self.canvas_lbl = tk.Label(root, bg="#121216"); self.canvas_lbl.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=12, pady=12)
        self.render()
    def _slider(self, parent, label, mn, mx, val):
        tk.Label(parent, text=label, bg="#1b1b22", fg="#9a9aa8").pack(anchor="w", pady=(6, 0))
        s = tk.Scale(parent, from_=mn, to=mx, orient=tk.HORIZONTAL, bg="#1b1b22", fg="white", highlightthickness=0, command=lambda _: self.render()); s.set(val); s.pack(fill=tk.X); return s
    def randomize(self): self.seed = random.randint(0, 999999); self.render()
    def pick_color(self):
        c = colorchooser.askcolor(color=self.base_hex, title="Pick Hull Tint")
        if c and c.__getitem__(1): self.base_hex = c.__getitem__(1); self.render()
    def import_ref(self):
        p = filedialog.askopenfilename(filetypes=(("Images", "*.png *.jpg *.jpeg *.webp"),))
        if p:
            hx, bev, den, shp = scan_reference_image(p); self.base_hex = hx; self.bevel.set(bev); self.density.set(den); self.shape_var.set(shp); self.render()
    def render(self):
        self.current_img = generate_panel(self.seed, self.base_hex, self.cols.get(), self.density.get()/100.0, self.bevel.get()/100.0, self.pipes.get(), self.truss.get(), self.accents.get(), self.shape_var.get(), 1.0)
        prev = self.current_img.copy(); prev.thumbnail((960, 760), Image.Resampling.LANCZOS)
        self._tk_img = ImageTk.PhotoImage(prev); self.canvas_lbl.config(image=self._tk_img)
    def export(self, scale=1.0):
        p = filedialog.asksaveasfilename(defaultextension=".png", filetypes=(("PNG Image", "*.png"),))
        if p: generate_panel(self.seed, self.base_hex, self.cols.get(), self.density.get()/100.0, self.bevel.get()/100.0, self.pipes.get(), self.truss.get(), self.accents.get(), self.shape_var.get(), scale).save(p)

if __name__ == "__main__":
    if "--bench" in sys.argv:
        t0 = time.perf_counter()
        im1 = generate_panel(42, "#8c7585", 5, 0.70, 0.75, True, True, True, "Wall (16:9)", 1.0)
        im2 = generate_panel(42, "#5c758c", 5, 0.70, 0.75, False, False, True, "Octagon (8)", 1.0)
        print("PANEL_FORGE_BENCH_OK:", im1.size, im2.size, round((time.perf_counter()-t0)*1000, 2), "ms"); sys.exit(0)
    rt = tk.Tk(); PanelApp(rt); rt.mainloop()
