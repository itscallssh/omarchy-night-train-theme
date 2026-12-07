# gen.py: Night Train palette -> colors.toml, base24, DESIGN contrast table, and app files mapped from Keeper's.
import re, os
K = "../keeper/theme/"
T = "theme/"
P = [  # key, name, hex, keeper hex
 ("background", "Night Run", "#10132a", "#11171e"),
 ("dark_background", "Tunnel", "#0b0d1f", "#0d1217"),
 ("darker_background", "Midnight Line", "#070816", "#090d11"),
 ("lighter_background", "Carriage Blue", "#181b36", "#19212a"),
 ("selection", "Window Glass", "#272b50", "#26323f"),
 ("muted", "Valley Mist", "#8790ab", "#7d8b98"),
 ("foreground", "Linen", "#e9e0cf", "#e3d9c6"),
 ("dark_foreground", "Letter Paper", "#b7ad9b", "#b3a994"),
 ("light_foreground", "Pillow", "#f1e9da", "#ede4d3"),
 ("bright_foreground", "Morning", "#fbf5ea", "#faf3e6"),
 ("accent", "Lamp Brass", "#f3c97a", "#e8a95b"),
 ("red", "Velvet", "#ea8579", "#e5806e"),
 ("yellow", "Window Gold", "#f4d595", "#ecc67e"),
 ("orange", "Firebox", "#eea06b", "#e7975f"),
 ("green", "Pine", "#a7c79a", "#a9c48f"),
 ("cyan", "Lake", "#86ccd0", "#7fc8bf"),
 ("blue", "Blue Hour", "#91abe6", "#89abd3"),
 ("magenta", "Dining Rose", "#dba1c3", "#d39dbb"),
 ("brown", "Mahogany", "#a86f50", "#a57b55"),
 ("bright_red", "Velvet, lit", "#f4a59a", "#f2a193"),
 ("bright_yellow", "Window Gold, lit", "#f9e4b4", "#f6dba3"),
 ("bright_green", "Pine, lit", "#c4dcb7", "#c4d9ad"),
 ("bright_cyan", "Lake, lit", "#a9dfe1", "#a3dcd4"),
 ("bright_blue", "Blue Hour, lit", "#b4c7ef", "#aec7e6"),
 ("bright_magenta", "Dining Rose, lit", "#ebc0d8", "#e5bcd3"),
]
EXTRA = {"#3b4a59": "#353f63", "#3c5b66": "#3b5372", "#d69548": "#dca95f", "#c4843c": "#c99549",
         "#c5a066": "#cfa863", "#7a6a4a": "#7d6a46", "#7a5a3c": "#7c5040", "#6f8fb8": "#6f86c4", "#2b3744": "#2a2e56"}
M = {k.lower(): v for _, _, v, k in P}; M.update(EXTRA)
C = {k: v for k, _, v, _ in P}

def lum(h):
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def cr(a, b):
    a, b = lum(a), lum(b); return (max(a, b) + 0.05) / (min(a, b) + 0.05)

os.makedirs(T, exist_ok=True)
order = ["accent", "selection", "muted", None, "background", "dark_background", "darker_background", "lighter_background", None,
         "foreground", "dark_foreground", "light_foreground", "bright_foreground", None,
         "red", "yellow", "orange", "green", "cyan", "blue", "magenta", "brown", None,
         "bright_red", "bright_yellow", "bright_green", "bright_cyan", "bright_blue", "bright_magenta"]
out = ['# Night Train: one overnight journey, from a mountain platform at dusk to the sea at sunrise.',
       '# Deep night-blue carriages, linen text and the brass of the reading lamp.', 'mode = "dark"', '']
for k in order:
    if k is None: out.append(""); continue
    out.append(f'{k} = "{C[k]}"')
    if k == "muted":
        out += [f'', f'splash_accent = "{C["accent"]}"', f'splash_foreground = "{C["light_foreground"]}"']
out += ['', '# One solid colour: lamp brass on the focused window, night glass on the rest.',
        f'hyprland_active_border = "rgba({C["accent"][1:]}ff)"', 'hyprland_inactive_border = "rgba(2a2e56aa)"', '']
open(T + "colors.toml", "w").write("\n".join(out))

def mapfile(src, dst, extra=()):
    s = open(K + src).read()
    s = re.sub(r"#[0-9a-fA-F]{6}", lambda m: M.get(m.group(0).lower(), m.group(0)), s)
    for a, b in extra: s = s.replace(a, b)
    left = [h for h in re.findall(r"#[0-9a-fA-F]{6}", s) if h.lower() in {k.lower() for _, _, _, k in P} - set(M.values())]
    open(T + dst, "w").write(s)
    return left
names = [("Keeper", "Night Train"), ("keeper", "night-train"), ("lighthouse", "night train")]
for f in ["btop.theme", "zellij.kdl", "vencord.theme.css"]:
    print(f, mapfile(f, f, names))
r, g, b = (int(C["background"][i:i+2], 16) for i in (1, 3, 5))
open(T + "chromium.theme", "w").write(f"{r},{g},{b}\n")
open(T + "keyboard.rgb", "w").write(C["accent"][1:] + "\n")
B = ["background", "lighter_background", "selection", "muted", "dark_foreground", "foreground", "light_foreground", "bright_foreground",
     "red", "orange", "yellow", "green", "cyan", "blue", "magenta", "brown", "dark_background", "darker_background",
     "bright_red", "bright_yellow", "bright_green", "bright_cyan", "bright_blue", "bright_magenta"]
nm = {k: n for k, n, _, _ in P}
y = ['system: "base24"', 'name: "Night Train"', 'author: "Saman Shirdel (itscallssh)"', 'variant: "dark"', 'palette:']
for i, k in enumerate(B):
    y.append(f'  base{i:02X}: "{C[k]}" # {nm[k]}')
open(T + "night-train-base24.yaml", "w").write("\n".join(y) + "\n")
rows = ["| Name | Key | Hex | on background | on selection |", "|---|---|---|---|---|"]
for k, n, v, _ in P:
    rows.append(f"| {n} | `{k}` | `{v}` | {cr(v, C['background']):.2f} | {cr(v, C['selection']):.2f} |")
open("/tmp/contrast.md", "w").write("\n".join(rows) + "\n")
print("\n".join(rows))
fx = {"btop.theme": [("the cold sea rises into the warm lamp", "the night valley rises into the reading lamp")],
      "vencord.theme.css": [("One night in a night train: night-sea surfaces, whitewash text, lamp-amber accent.", "One overnight journey: night-blue carriages, linen text, lamp-brass accent."),
                            ("night-train-amber", "night-train-brass"), ("night-train-seaglass", "night-train-lake")]}
for f, rs in fx.items():
    s = open(T + f).read()
    for a, b in rs: s = s.replace(a, b)
    open(T + f, "w").write(s)
