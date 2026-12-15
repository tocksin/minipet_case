# Mini PET case

A 3D-printed, Commodore 64-style wedge case for the Tynemouth **Mini PET v1.48** board and the TexElec **Petskey v1.1** keyboard. It prints in four pieces without supports and screws together with M3 hardware.

![The finished case from the front](docs/images/photo_front.jpg)

![The finished case from the rear right](docs/images/photo_rear.jpg)

## The built case

The photos show the case as built from `stl/printed/`:

- **Top:** two halves in transparent PETG, printed deck-down on a textured plate. The deck comes out frosted rather than clear; the keyboard PCB and the READY LED show through, finer detail does not.
- **Base:** black, floor-down. The right half is PLA and the left half is PETG, and the two blacks match closely enough that the join does not show.
- **Badge:** the "MINI PET" lettering is a separate 1 mm insert in black PLA, pressed into the lettered slot at the back left of the deck. Its letter shapes are fitted to the legends on the Petskey keycaps.
- **Deck styling:** five grooves run across the back of the deck, C64C-style. The two small holes above the keys are for pressing RESET and NMI with a pen, and the larger one is the READY LED window.
- **Seam:** the top is split down the middle to fit the printer bed, so a seam line runs front to back through the deck. Two screws through a flange inside the case hold the halves together.
- **Rear:** three open notches expose the Mini PET's IEEE-488, user-port and datasette edge connectors.
- **Right side:** one notch for the power and video jacks.

Total filament for the four case parts was about 540 g, and each top half took about 15 hours at the slow, clarity-oriented settings below.

Rendered views:

![Assembled case, rendered](docs/images/preview_assembled.png)

| | |
|---|---|
| Size | 404 × 222 mm; 49 mm tall at the back, about 23 mm at the front |
| Keyboard slope | 7° |
| Pieces | top left, top right, base left, base right (split down the middle to fit a 256 mm bed), plus an optional "MINI PET" badge insert |
| Printer used | Bambu Lab A1, 0.4 mm nozzle, 0.2 mm layers |

## Which files to use

| Folder | What it is | Status |
|---|---|---|
| `stl/printed/` | The case exactly as built | Printed and assembled. Works, with the known issues below. |
| `stl/v3/` | A revised case that fixes those issues | **Not printed or sliced.** Passes the automated checks only. |
| `stl/test/` | Fit-test and practice pieces | Printed |

If you are building one, read "Known issues" first and then decide between the two.

**Board dimensions are not from a maker's drawing.** They were measured from photos and ruler readings and then corrected with a printed fit test against the real boards. Print `stl/test/minipet_fit_test.stl` and `docs/MiniPET_case_check_template.pdf` (at 100%) and check them against your own boards before committing to the large parts.

## Known issues with the printed version

1. **The two ribbon plugs touch.** The keyboard's ribbon plug and the Mini PET's ribbon plug meet inside the case. It assembles, but there is no spare room. v3 moves the Mini PET 11 mm back and makes the case 11 mm deeper.
2. **Left top half: nuts are not held.** Its eight nut pockets (four keyboard, four top-to-base) open toward the screw head, so the screw pushes the nut out. On the built case those nuts were heat-staked in with a soldering iron. The right half (second version) and v3 use side-entry slots instead, where the screw pulls the nut into the plastic.
3. **PETG shrinkage.** The top was printed in PETG without a shrinkage allowance. The right top half was reprinted with its keyboard bosses moved 1.6 mm away from the seam, and with oval holes giving ±0.6 mm of float. If you print the top in PLA, that 1.6 mm offset may be wrong for you (`KB_RIGHT_SHIFT` in `params.py`).

## Printing

All parts print **without supports**. The STLs are already in print orientation.

| Part | Orientation | Size on the bed (printed version) |
|---|---|---|
| `top_left.stl`, `top_right.stl` | Upside down, sloped deck flat on the bed | 202 × 223.4 × 47.1 mm |
| `base_left.stl`, `base_right.stl` | Floor flat on the bed | 202 × 222 × 21 mm |
| `badge_insert.stl` | Flat | 96.4 × 13.4 × 1.0 mm |

What was used for the built case:

- **Base:** black PLA (right half) and black PETG (left half), stock 0.2 mm settings. About 110 g each.
- **Top:** transparent PETG, about 155–162 g and 15 hours per half, with settings chosen for clarity: flow ratio 0.98, max volumetric speed 2.5 mm³/s, part fan 10–20%, 100% infill, and Aligned Rectilinear for both the sparse and internal solid infill patterns. Through a textured plate the result is translucent rather than clear; the READY LED shows through.
- **Badge insert:** black PLA, under 1 g. It drops into the lettered slot on the deck. Without it the slot reads as engraved lettering.

The lettered slot is on the bed face, so each stroke closes with a 48° ridged roof instead of a flat ceiling. Nothing in it has to bridge.

![Badge slot roof](docs/images/preview_slot_roof.png)

## Fasteners (M3 button-head screws, nuts and washers)

| Joint | Screws | Nuts | Where the nut sits (printed version) |
|---|---|---|---|
| Keyboard to top | 8 × M3×6 + washers | 8 | Left half: open pocket (heat-staked). Right half: side-entry slot. |
| Top to base | 8 × M3×8 + washers | 8 | Left half: open pocket (heat-staked). Right half: side-entry slot. |
| Mini PET to base | 6 × M3×8 + washers | 6 | Side slot in each post |
| Base halves | 3 × M3×10 + washers | 3 | Drop-in slot in the right-hand rib |
| Top halves | 2 × M3×10 + washers | 2 | Drop-in slot in the right-hand flange |

Total: 8 × M3×6, 14 × M3×8, 5 × M3×10, 27 nuts, about 27 washers. Clearance holes are drawn at 3.8 mm so screws drop through. The Mini PET's own mounting holes are about 4.1 mm, so its screws need washers.

## Assembly

1. **Base.** Drop 3 nuts into the slots on the right half's seam ribs, push the halves together, and fit 3 × M3×10 from the left.
2. **Mini PET.** Slide a nut into the side slot of each of the 6 posts, set the board on the posts with the edge connectors toward the back, and fit 6 × M3×8 with washers.
3. **Top halves.** Lay both halves upside down. Drop 2 nuts into the right flange's slots and join the halves with 2 × M3×10 from the left.
4. **Nuts in the top.** Still upside down, load the 8 keyboard nuts and the 8 top-to-base nuts (stake the left half's nuts on the printed version).
5. **Keyboard.** Lay the keyboard face down into the top, keycaps through the openings, and fit 8 × M3×6 with washers.
6. **Ribbon cable.** Plug it into both boards.
7. **Close.** Turn the base over and lower it onto the upturned top; its lip drops inside the walls. Fit 8 × M3×8 through the counterbores in the base, then turn the case right side up.

![Exploded view with fasteners](docs/images/preview_exploded_fasteners.png)

## Features

- **Rear:** notches for the IEEE-488, user-port and datasette edge connectors.
- **Right side:** a notch for the power and video jacks.
- **Deck:** two 4 mm holes for pressing RESET and NMI with a pen, and a 5 mm window over the READY LED.
- **Base:** vent slots and edge rests under the Mini PET, and fins that back up the keyboard where it has no screws.

## Source

The parts are generated by Python (`manifold3d`, `numpy`; `scipy`, `shapely`, `Pillow` and `reportlab` for some checks, previews and the template).

- `src/printed/` reproduces `stl/printed/`.
- `src/v3/` reproduces `stl/v3/`.

In either folder:

```
python3 gen_case.py                 # writes the parts into stl/
python3 checks/fit_check.py         # boards against the case (v3: also board against board)
python3 checks/make_fasteners.py    # writes the fastener and nut lists used below
python3 checks/watertight.py stl/top_left.stl
python3 checks/overhang_check.py stl/top_left.stl
python3 checks/fastener_check.py stl/top_left.stl checks/fasteners_top_left.json
python3 checks/nut_clamp_check.py stl/top_left.stl checks/nuts_top_left.json
python3 checks/sliver_fast.py stl/top_left.stl
python3 checks/thin_check.py stl/top_left.stl
python3 checks/cantilever_check.py stl/top_left.stl
```

All dimensions live in `params.py`. `make_test.py` builds the Mini PET fit-test piece and `template.py` the 1:1 paper template.

### What the checks say

| Check | Printed version | v3 |
|---|---|---|
| Watertight | Pass | Pass |
| Boards against the case | Pass | Pass |
| Board against board | Not tested by this version's script; the plugs overlap in the model and touch in the real case | Pass (5.6 mm between the plugs) |
| Fastener and tool clearance | Pass | Pass |
| Nut clamp (screw pulls the nut into the part) | **Fails on the left top half** (8 nuts); passes elsewhere | Pass |
| Overhangs | Only short bridges: counterbore helper layers, 5.9 mm nut-slot ceilings, 1.4 mm groove floors | Same |
| Slivers | Only the deliberate 0.2 mm bridge-layer slots in the base | Same |

## Estimates to check on your own parts

- Cherry MX housing height (11.6 mm) and pin length under the PCB (3.5 mm).
- Mini PET components are assumed under 10 mm tall, except the keyboard header with its ribbon plug (20 mm).
- Ribbon plug sizes, edge-connector plug widths and jack heights came from photos.

## Future ideas

Things I would add if I got more ambitious. None of these is designed or in the STLs yet.

- **Power switch on the case.** The case has no power switch. Adding one means modifying the Mini PET by soldering extra wires to the board, and a panel-mount switch in the case.
- **Reset button on the case.** Reset is currently reached with a pen through a hole in the deck. A panel-mount button wired to the board would bring it out properly. Together with the power switch, that is two panel-mount parts and two new openings in the case.
- **READY LED at the top of the case.** The LED currently stays on the board and shows through the deck. Bringing it up to the case surface would need a new LED and probably a 3D-printed spacer to hold it.

## Credits

Designed by tocksin with Claude (Anthropic). The Mini PET is by Tynemouth Software and the Petskey keyboard by TexElec; this case is an independent project and is not affiliated with either.

## License

MIT. See `LICENSE`.
