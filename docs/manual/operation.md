# Operation

The Raspberry Pi monitors and controls the board over I²C. Install the `power-hat` service for automatic shutdown (see [Installation](installation.md)).

| State | Behaviour | LEDs |
| --- | --- | --- |
| Mains power | The adapter powers the Pi and charges the battery. | PWR on; CHG on while charging |
| Battery power | The battery powers the Pi with no interruption. | PWR on; CHG off |
| Low battery | The `power-hat` service shuts the Pi down at 5 % charge. | PWR on until the shutdown completes |
| Off (ship mode) | After a shutdown on battery, the board disconnects the battery. Battery drain: 11 µA. | All off |
| Hardware cut-off | If no software acts, the output switches off at 5.6 V pack voltage (2.8 V per cell). | PWR off |

## Turning on and off

| Task | Action |
| --- | --- |
| Turn on | Plug in the USB-C adapter, or press SW1 briefly to start from battery. |
| Turn off | Shut down the Pi with `sudo poweroff`. On battery, the board then switches itself off. On mains, the board stays on and the Pi halts: Unplug the adapter, or restart the Pi with its power button. |
| Restart after a power cut | Reconnect the adapter. The board wakes and the Pi starts, even if the battery was flat. |

!!! danger "Unplugging the pack"
    **Do not unplug the pack from J3 while the Pi runs on battery.** The Pi loses power at once, which can corrupt its SD card or SSD. With the adapter connected, unplugging the pack is safe.

## Pack protection cut-off

If the pack's protection switches the pack off, for example after a deep discharge, connect the adapter. The pack switches on again when it accepts charge. Without the adapter, the Pi loses power without a clean shutdown.

## Temperature limits

| Condition | Min | Max | Notes |
| --- | --- | --- | --- |
| Running, on the adapter or on battery | 0 °C | 45 °C | Air around the board and the pack |
| Charging the pack | 0 °C | 45 °C | Not enforced by the board |
| Storage, board only | −20 °C | 60 °C | In its anti-static bag |

**Vehicles:** Do not leave the board or the pack in a parked vehicle in hot weather. Cabin temperatures can exceed 60 °C.

!!! danger "Cold"
    **Do not charge the pack below 0 °C.** Charging below 0 °C permanently damages the cells and can cause an internal short circuit. Let a cold pack warm to room temperature before connecting the adapter.

## Shutdown hook

The shutdown hook (installed with the service) runs at the end of every power-off:

| Situation | Action |
| --- | --- |
| No adapter | Ship mode: The board switches off. |
| Adapter connected, low-battery shutdown | Power-cycles the Pi, so it starts again on mains. |
| Adapter connected, normal shutdown | Nothing: The Pi halts and the board stays on. |
| Reboot | Nothing. |
