# Alveo U50 cooling shroud

A 3D-printable duct that slides over the tail of an AMD/Xilinx Alveo U50 and pushes air front-to-back through its passive heatsink with two 40 mm fans in series. Built for a desktop case (Fractal Meshify 2 XL, ROG Strix X870E-E bottom slot), where no server airflow exists.

Write-up: [Rescuing a mystery Alveo U50 without a JTAG cable](https://yodadayo.substack.com/p/rescuing-a-mystery-alveo-u50-without)

## Files

| File | What it is |
| --- | --- |
| `u50_shroud_v6.py` | Parametric CadQuery source |
| `u50_shroud_v6.stl` | Print-ready shroud, oriented flange-down |
| `u50_shroud_v6.step` | CAD exchange file |
| `u50_fit_test_v6.stl` | First 8 mm of the sleeve: print this first to check the fit |

## Result

With both fans at a flat 70% (DC mode), the FPGA held 54 to 55 °C and the HBM 48 to 50 °C over a 30-minute soak at 16.8 W board power. That is a light load; heavier designs on the fabric are untested.

## Printing

- **Print the fit test first.** Card tails vary, and so do printers.
- **Printer compensation:** my printer makes inside dimensions 0.4 to 0.55 mm undersize. `CLR` (per-side clearance) is 0.5 mm to absorb that. Adjust it for yours.
- **Measure across the cover screws.** The tail measured 55.1 mm across the screw heads against a 54.0 mm body; the sleeve has to clear the screws, not just the body.
- **Grip** comes from 0.4 mm crush ribs (`CRUSH_H`) on both faces and the top edge. Raise or lower them if the fit is loose or tight.
- **Orientation:** fan flange on the bed, sleeve pointing up. No supports needed.
- **Material:** PETG recommended. PLA works for fit checks, but the card runs warm.

## Fans and screws

- Two 40 × 40 × 15 mm fans stacked in series (the build used Delta 40 mm fans).
- 4 × M3×35 self-tapping screws through both fans into blind 8 mm holes in the flange (`SCREW_D = 2.8`). For heat-set inserts, set `SCREW_D = 4.0`.
- Air flows into the duct and out through the I/O bracket: the U50 supports front-to-back airflow only.

## Regenerating

```bash
pip install cadquery
python3 u50_shroud_v6.py   # writes u50_shroud.stl, u50_shroud.step, u50_fit_test.stl
```

The key measurements (`CARD_T`, `CARD_H`, `TAIL_TOP`, `TAIL_PCB_BOTTOM`) were taken from one card with calipers. Check yours.

## Licence

MIT. No warranty: you are putting a printed part next to a 75 W card.
