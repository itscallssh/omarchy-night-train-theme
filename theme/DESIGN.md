# Night Train: design notes

## The story
One overnight journey, told in eight plates, from a mountain platform at dusk to a small harbour town at sunrise.

1. **The Platform**: alpenglow on the peaks, the station lamps just lit, steam from the engine.
2. **The Compartment**: mahogany and velvet, a brass lamp, tea and a letter, the moonlit valley outside.
3. **The Viaduct**: the train crosses a stone bridge above rivers of fog.
4. **The Dining Car**: white tablecloths, rose lamps, one red rose.
5. **The Snow Halt**: a tiny station in the snow, one lamp, smoke from the chimney.
6. **The Berth**: a made bed, a book and spectacles, the full moon on a lake.
7. **The Lake**: the lit carriages mirrored in still water under the Milky Way.
8. **Arrival**: the sea turns peach and gold as the train curves into town.

## Colour
The interface is the night outside the window (deep blue carriage surfaces), the text is linen, never pure white, and the strong colour is the brass of the reading lamp. The rest is taken from the plates: velvet seats, window gold, the firebox, pine, the lake, the blue hour sky, the rose lamps of the dining car and the mahogany panels.

Border: one solid colour, Lamp Brass `#f3c97a` on the focused window, a quiet night glass `rgba(2a2e56aa)` on the rest. No gradient, no animation.

## Contrast (WCAG ratio)
| Name | Key | Hex | on background | on selection |
|---|---|---|---|---|
| Night Run | `background` | `#10132a` | 1.00 | 1.35 |
| Tunnel | `dark_background` | `#0b0d1f` | 1.05 | 1.42 |
| Midnight Line | `darker_background` | `#070816` | 1.09 | 1.47 |
| Carriage Blue | `lighter_background` | `#181b36` | 1.09 | 1.24 |
| Window Glass | `selection` | `#272b50` | 1.35 | 1.00 |
| Valley Mist | `muted` | `#8790ab` | 5.75 | 4.27 |
| Linen | `foreground` | `#e9e0cf` | 13.95 | 10.36 |
| Letter Paper | `dark_foreground` | `#b7ad9b` | 8.24 | 6.12 |
| Pillow | `light_foreground` | `#f1e9da` | 15.16 | 11.25 |
| Morning | `bright_foreground` | `#fbf5ea` | 16.85 | 12.50 |
| Lamp Brass | `accent` | `#f3c97a` | 11.71 | 8.69 |
| Velvet | `red` | `#ea8579` | 7.08 | 5.25 |
| Window Gold | `yellow` | `#f4d595` | 12.88 | 9.56 |
| Firebox | `orange` | `#eea06b` | 8.60 | 6.38 |
| Pine | `green` | `#a7c79a` | 9.82 | 7.29 |
| Lake | `cyan` | `#86ccd0` | 10.07 | 7.47 |
| Blue Hour | `blue` | `#91abe6` | 7.99 | 5.93 |
| Dining Rose | `magenta` | `#dba1c3` | 8.62 | 6.40 |
| Mahogany | `brown` | `#a86f50` | 4.40 | 3.27 |
| Velvet, lit | `bright_red` | `#f4a59a` | 9.31 | 6.91 |
| Window Gold, lit | `bright_yellow` | `#f9e4b4` | 14.61 | 10.85 |
| Pine, lit | `bright_green` | `#c4dcb7` | 12.42 | 9.22 |
| Lake, lit | `bright_cyan` | `#a9dfe1` | 12.48 | 9.26 |
| Blue Hour, lit | `bright_blue` | `#b4c7ef` | 10.76 | 7.98 |
| Dining Rose, lit | `bright_magenta` | `#ebc0d8` | 11.37 | 8.44 |

All text colours pass AA (4.5) on the background; Mahogany `brown` (4.40) is for decoration only.

## Motion
Eight loops and three intros, 3840x2160 at 30 fps, H.264 bt709, seamless.
- The Platform: intro, dusk deepens and the station lamps and carriage windows come on one by one; loop, steam from the engine, flickering lamps, clouds drifting over the peaks.
- The Compartment: the carriage rocks gently, the lamp breathes, tea steams, lights slide past the window and the village lights twinkle.
- The Viaduct: intro, the windows light up along the train; loop, fog flows through the valley, smoke drifts, stars twinkle.
- The Dining Car: the car rocks, rose lamps flicker, glasses glint, lights pass outside.
- The Snow Halt: intro, the lamp, the cabin and the carriages light up; loop, snow in three depths, smoke from the chimney and the engine.
- The Berth: moonlight glitters on the lake, the reading lamp breathes, the berth rocks.
- The Lake: ripples in the water and the reflected windows, glints on the moon path, mist on the lake, stars.
- Arrival: the sea ripples and sparkles, clouds drift, steam rises from the engine.
