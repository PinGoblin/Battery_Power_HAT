# I²C bus and errors

The I²C layer and the exception classes are now part of the battery library: See [I²C bus and errors](../../battery/reference/bus.md). `power_hat.bus` and `from power_hat import PowerError` still work and give the same objects, so one `except PowerError` catches errors from both libraries.

::: power_hat.bus
    options:
      members: false
