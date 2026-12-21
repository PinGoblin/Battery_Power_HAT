# Pack renders

Draws the images in `docs/pack-dual/images/` and `docs/pack-quad/images/` straight from the KiCad board files: labelled top and bottom views, and angled views with and without cells.

```sh
cd tools/pack_render
cp /path/to/Battery_Pack_DUAL.kicad_pcb dual.kicad_pcb
cp /path/to/Battery_Pack_QUAD.kicad_pcb quad.kicad_pcb
python3 labels.py out          # writes out/pack-{dual,quad}-{top,bottom,3d,3d-cells}.png
```

Needs Python 3 with Pillow and NumPy. The label text and leader positions are in `labels.py`; move a label there if its leader crosses silkscreen after a layout change.

The QUAD images in this commit come from the planned Ver 1.2 layout (QUAD hand edits applied to a copy). Re-run once the QUAD board file is updated.
