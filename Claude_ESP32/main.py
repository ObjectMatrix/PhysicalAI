# MicroPython for a classic ESP32 with a USB-to-serial adapter.
# The LED stays off until a command arrives. BREATHE n fades it n times.
import sys
import math
from machine import Pin, PWM
from time import ticks_ms, ticks_diff, sleep_ms

led = PWM(Pin(2), freq=1000, duty_u16=0)
key = Pin(4, Pin.IN, Pin.PULL_UP)

def light(on):
    led.duty_u16(65535 if on else 0)

def breathe(times):
    for _ in range(times):
        for i in range(200):  # one breath, about 4 seconds
            if i < 80:        # inhale
                x = (1 - math.cos(math.pi * i / 80)) / 2
            else:             # slower exhale
                x = (1 + math.cos(math.pi * (i - 80) / 120)) / 2
            led.duty_u16(int(65535 * x * x))
            sleep_ms(20)
        light(False)
        sleep_ms(800)         # pause between breaths

def flash(pattern):
    for i, symbol in enumerate(pattern):
        if i:
            sleep_ms(300 if pattern[i-1] == ' ' else 150)
        if symbol != ' ':
            light(True)
            sleep_ms(150 if symbol == '.' else 450)
            light(False)

def listen():
    light(True)
    sleep_ms(1000)
    light(False)
    start = ticks_ms()
    down = False
    taps = []
    while ticks_diff(ticks_ms(), start) < 6000:
        if (key.value() == 0) != down:
            sleep_ms(20)
            if (key.value() == 0) != down:
                down = not down
                if down:
                    began = ticks_ms()
                else:
                    taps.append(str(ticks_diff(ticks_ms(), began)))
        sleep_ms(5)
    if down:
        return 'INCOMPLETE'
    return ','.join(taps) or 'NONE'

while True:
    cmd = sys.stdin.readline().strip()
    if cmd == 'PING':
        print('LAB:READY')
    elif cmd == 'LISTEN':
        print('LAB:' + listen())
    elif cmd.startswith('PLAY ') and 5 < len(cmd) <= 20 and all(c in '.- ' for c in cmd[5:]):
        try:
            flash(cmd[5:])
        finally:
            light(False)
        print('LAB:DONE')
    elif cmd in ('BREATHE 1', 'BREATHE 2', 'BREATHE 3', 'BREATHE 4', 'BREATHE 5'):
        try:
            breathe(int(cmd[-1]))
        finally:
            light(False)
        print('LAB:DONE')
    else:
        print('LAB:INVALID')