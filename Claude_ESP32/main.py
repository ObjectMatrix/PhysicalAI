# MicroPython for a classic ESP32 with a USB-to-serial adapter.
# The LED stays off until a command arrives. BREATHE n fades it n times.
# Acts as the firmware side of the classroom MCP bridge: reads newline-delimited
# commands from stdin (USB UART), drives PWM LED output and debounced button input,
# and emits LAB:-prefixed responses so serial noise cannot corrupt the protocol.

import math
import sys
from time import sleep_ms, ticks_diff, ticks_ms

from machine import PWM, Pin

# GPIO 2 drives the onboard or external LED via 1 kHz PWM; GPIO 4 reads an active-low button.
led = PWM(Pin(2), freq=1000, duty_u16=0)
key = Pin(4, Pin.IN, Pin.PULL_UP)


def light(on):
    """Set full brightness (65535) or off (0) using the same PWM channel as breathe()."""
    led.duty_u16(65535 if on else 0)


def breathe(times):
    """Fade the LED through `times` asymmetric inhale/exhale cycles with a short rest."""
    for _ in range(times):
        for i in range(200):  # 200 steps * 20 ms = ~4 s per breath
            if i < 80:  # Raised-cosine inhale curve
                x = (1 - math.cos(math.pi * i / 80)) / 2
            else:  # Slower cosine decay on exhale
                x = (1 + math.cos(math.pi * (i - 80) / 120)) / 2
            # Square x for perceptual gamma-like dimming so low brightness looks smooth.
            led.duty_u16(int(65535 * x * x))
            sleep_ms(20)
        light(False)
        sleep_ms(800)  # Pause between breaths


def flash(pattern):
    """Render a validated Morse string (dots, dashes, and single spaces) as LED pulses."""
    for i, symbol in enumerate(pattern):
        # Insert inter-element (150 ms) or inter-character (300 ms) gaps after the first symbol.
        if i:
            sleep_ms(300 if pattern[i - 1] == " " else 150)
        if symbol != " ":
            light(True)
            sleep_ms(150 if symbol == "." else 450)
            light(False)


def listen():
    """Cue the student with a 1 s flash, then measure active-low button press durations."""
    light(True)
    sleep_ms(1000)
    light(False)

    start = ticks_ms()
    down = False
    taps = []

    # Sample for 6 seconds using ticks_diff so 30-bit millisecond counter wrap is safe.
    while ticks_diff(ticks_ms(), start) < 6000:
        if (key.value() == 0) != down:
            # Double-check state after 20 ms to filter mechanical contact bounce.
            sleep_ms(20)
            if (key.value() == 0) != down:
                down = not down
                if down:
                    began = ticks_ms()
                else:
                    taps.append(str(ticks_diff(ticks_ms(), began)))
        sleep_ms(5)

    # Flag a held button at window end so the host knows the last tap was cut off.
    if down:
        return "INCOMPLETE"
    return ",".join(taps) or "NONE"


# Main command loop over USB CDC/UART stdin; always reset the LED on exceptions.
while True:
    cmd = sys.stdin.readline().strip()
    if cmd == "PING":
        print("LAB:READY")
    elif cmd == "LISTEN":
        print("LAB:" + listen())
    elif (
        cmd.startswith("PLAY ")
        and 5 < len(cmd) <= 20
        and all(c in ".- " for c in cmd[5:])
    ):
        try:
            flash(cmd[5:])
        finally:
            light(False)
        print("LAB:DONE")
    elif cmd in ("BREATHE 1", "BREATHE 2", "BREATHE 3", "BREATHE 4", "BREATHE 5"):
        try:
            breathe(int(cmd[-1]))
        finally:
            light(False)
        print("LAB:DONE")
    else:
        print("LAB:INVALID")
