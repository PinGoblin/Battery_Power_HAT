# Installation

**Minimum connections for 3 packs:** 4 XT30 male-to-female leads, 18 AWG or heavier.

- 3 packs to SLOT 1, SLOT 2 and SLOT 3 **(Required)**
- OUT to the device you are powering **(Required)**

**Fewer packs:** 2 packs need 3 leads. With 1 pack, plug the pack straight into the device instead: The adapter adds nothing.

![PinGoblin 2S to 6S Battery Pack Series Adapter top view with labelled slot inputs, slot LEDs, fuse holder, power switch and output](images/series-adapter-top.png)

*Each slot has 2 LEDs: The upper LED is red, the lower LED is green.*

## 1. Prepare the packs

1. Use packs of one type only: All PinGoblin Battery Pack DUAL, or all PinGoblin Battery Pack QUAD.
2. Charge every pack fully on the PinGoblin 2S Battery Power HAT+ or a 2S charger. Packs at different charge levels drop out one after another as they run down.
3. Switch every pack OFF.

!!! danger "Mixed packs"
    **Do not use a PinGoblin Battery Pack DUAL and a PinGoblin Battery Pack QUAD together.** The DUAL runs flat first, and each of its cells carries the full output current.

## 2. Connect

1. Switch the adapter OFF.
2. Connect each pack to a slot with an XT30 male-to-female lead: Female end to the slot, male end to the pack. Any slot works; an unused slot can stay empty.
3. Connect OUT to the device with an XT30 male-to-female lead: Male end to OUT, female end to the device. Check that the device accepts the full output voltage (up to 25.2 V with 3 packs).
4. Switch every pack ON. Each slot with a pack shows green.
5. Switch the adapter ON. The output is live.

!!! danger "PinGoblin 2S Battery Power HAT+"
    **Never connect OUT to the PinGoblin 2S Battery Power HAT+.** The adapter supplies up to 25.2 V; the PinGoblin 2S Battery Power HAT+ accepts 8.4 V at most and is destroyed. Label the output lead with its voltage.

## Charging

Charge each pack on its own, on the PinGoblin 2S Battery Power HAT+ or a 2S charger. Never connect a charger or power supply to the adapter: There is no balancing between packs, and a pack that is OFF blocks the charge.

## Other equipment

The adapter powers any equipment that works over the full output range for the number of packs fitted (see [Specifications](specifications.md)), draws 5 A or less continuously, and has its own input below 30 V. With 3 full packs the output is 25.2 V: Equipment rated 24 V nominal is not always rated for this.
