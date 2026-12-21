"""Labelled manual images for the PinGoblin Battery Pack DUAL and QUAD.
python3 labels.py  (needs dual.kicad_pcb and quad.kicad_pcb next to render_pack.py)"""
import sys; sys.path.insert(0, '.')
from render_pack import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
# KiCad coords. top/bottom labels: pos = board x; left/right: pos = board y
DUAL_TOP = [
    ((55.45, 58.59), 'D4  Cell 2 warning light', 'left', 56.6),
    ((58.6, 62.41), 'BT2  Cell 2 holder', 'left', 62.6),
    ((96.5, 74.5), 'RT1  Temperature sensor, under the heat pad', 'left', 68.8),
    ((52.85, 81.99), 'J2  I²C monitor header', 'left', 80.6),
    ((58.6, 86.41), 'BT1  Cell 1 holder', 'left', 86.6),
    ((55.35, 90.31), 'D3  Cell 1 warning light', 'left', 92.4),
    ((53.5, 95.5), 'Mounting hole (×4)', 'left', 98.2),
    ((70.75, 62.41), '− end (spring)', 'top', 72.0),
    ((121.75, 62.41), '+ end', 'top', 118.0),
    ((68.25, 86.41), '+ end', 'bottom', 70.0),
    ((119.25, 86.41), '− end (spring)', 'bottom', 116.0),
    ((135.75, 61.9), 'SW1  ON / OFF switch', 'right', 63.38),
    ((136.4, 74.15), 'J1  XT30 output', 'right', 74.15),
    ((135.86, 85.7), 'Q1, Q2  Protection MOSFETs', 'right', 85.7),
]
DUAL_BOT = [
    ((123.90, 66.65), 'TP3  B+', 'left', 64.5),
    ((125.25, 72.25), 'TP5  P+', 'left', 71.6),
    ((132.67, 76.75), 'TP4  P−', 'left', 78.0),
    ((126.38, 87.13), 'TP1  B−', 'left', 87.13),
    ((54.76, 74.49), 'TP2  B_MID', 'right', 74.49),
    ((52.85, 81.99), 'J2  I²C monitor header', 'right', 82.5),
    ((129.9, 69.15), 'F1  10 A fuse', 'top', 128.0),
    ((113.15, 72.81), 'SW2  I²C address switches', 'bottom', 108.0),
    ((74.3, 82.85), 'Manual QR code', 'bottom', 70.0),
]
QUAD_TOP = [
    ((55.45, 58.59), 'D4  Cell 2 pair warning light', 'left', 56.6),
    ((58.6, 62.50), 'BT4  Cell 2 pair', 'left', 62.8),
    ((96.53, 74.5), 'RT2  Temperature sensor, under the heat pad', 'left', 74.5),
    ((58.6, 86.58), 'BT2  Cell 2 pair', 'left', 86.58),
    ((96.5, 98.5), 'RT1  Temperature sensor, under the heat pad', 'left', 92.6),
    ((52.85, 105.99), 'J2  I²C monitor header', 'left', 104.6),
    ((58.6, 110.67), 'BT3  Cell 1 pair', 'left', 110.67),
    ((75.0, 122.71), 'Heat pad (one in each slot)', 'left', 122.4),
    ((58.6, 134.75), 'BT1  Cell 1 pair', 'left', 134.0),
    ((55.35, 138.65), 'D3  Cell 1 pair warning light', 'left', 139.6),
    ((53.5, 143.5), 'Mounting hole (×4)', 'left', 145.2),
    ((70.65, 62.5), '− end (spring)', 'top', 72.0),
    ((121.65, 62.5), '+ end', 'top', 118.0),
    ((68.15, 134.75), '+ end', 'bottom', 70.0),
    ((119.15, 134.75), '− end (spring)', 'bottom', 116.0),
    ((135.80, 80.60), 'SW1  ON / OFF switch', 'right', 80.6),
    ((136.35, 98.15), 'J1  XT30 output', 'right', 98.15),
    ((135.86, 109.2), 'Q1, Q2  Protection MOSFETs', 'right', 109.2),
]
QUAD_BOT = [
    ((136.40, 72.50), 'TP3  B+', 'left', 72.5),
    ((136.35, 90.75), 'TP5  P+', 'left', 88.6),
    ((129.85, 95.65), 'F1  10 A fuse', 'left', 94.6),
    ((132.67, 100.75), 'TP4  P−', 'left', 100.75),
    ((126.38, 111.13), 'TP1  B−', 'left', 111.13),
    ((130.00, 128.10), 'F2  Cell 1 pair resettable fuse', 'left', 128.1),
    ((57.10, 69.46), 'F3  Cell 2 pair resettable fuse', 'right', 69.46),
    ((70.25, 67.85), 'Manual QR code', 'top', 70.25),
    ((54.76, 98.49), 'TP2  B_MID', 'right', 98.49),
    ((52.85, 105.99), 'J2  I²C monitor header', 'right', 106.5),
    ((113.15, 96.81), 'SW2  I²C address switches', 'bottom', 108.0),
]
for name, pcb, top, bot in (('dual', 'dual.kicad_pcb', DUAL_TOP, DUAL_BOT), ('quad', 'quad.kicad_pcb', QUAD_TOP, QUAD_BOT)):
    bd = Board(pcb)
    img, cv, _ = flat_view(bd, 20, 'F'); labelled(img, cv, top).save(f'{OUT}/pack-{name}-top.png')
    img, cv, _ = flat_view(bd, 20, 'B'); labelled(img, cv, bot).save(f'{OUT}/pack-{name}-bottom.png')
    iso(bd, 14).save(f'{OUT}/pack-{name}-3d.png')
    iso(bd, 14, cells=True, sw_pos='ON').save(f'{OUT}/pack-{name}-3d-cells.png')
print('ok')
