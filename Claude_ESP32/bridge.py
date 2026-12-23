"""Run on the Mac. Only fixed commands and validated Morse signals go to USB."""
import sys, time, threading, json, re
from pathlib import Path
import serial
from serial.tools import list_ports
from mcp.server.fastmcp import FastMCP

server = FastMCP("Classroom Morse")
lock = threading.Lock()
port = None

def exchange(command, wait=12):
    with lock:
        if not port:
            raise RuntimeError("Choose the ESP32 serial port first.")
        with serial.Serial(port, 115200, timeout=0.25, write_timeout=2) as usb:
            time.sleep(2)  # Some boards reset when the port opens.
            usb.reset_input_buffer()
            usb.write((command + "\n").encode("ascii"))
            end = time.monotonic() + wait
            while time.monotonic() < end:
                line = usb.readline().strip()
                if line.startswith(b"LAB:"):
                    return line[4:].decode("ascii")
            raise RuntimeError("No reply. Close Thonny, reset the ESP32 and check main.py.")

@server.tool()
def blink_morse(pattern: str) -> str:
    """Play 1-3 Morse letters. Each has 1-5 dots/dashes. Separate letters by one space. SOS is ... --- ..."""
    if len(pattern) > 15 or not re.fullmatch(r"[.\-]{1,5}( [.\-]{1,5}){0,2}", pattern):
        return "Invalid pattern. Use 1-3 groups, up to 15 characters total."
    if exchange("PLAY " + pattern) != "DONE":
        raise RuntimeError("Unexpected response")
    return "Board finished the requested pattern. Ask the student what they saw."

@server.tool()
def breathe(times: int = 3) -> str:
    """Fade the LED in and out like slow breathing, 1-5 times, then leave it off."""
    if not 1 <= times <= 5:
        return "Invalid count. Use 1 to 5."
    if exchange(f"BREATHE {times}", wait=30) != "DONE":
        raise RuntimeError("Unexpected response")
    return "Board finished breathing. Ask the student what they saw."

@server.tool()
def read_taps() -> str:
    """Record one Morse letter. Tell student BEFORE calling to wait for a one-second light, then tap after it goes dark within six seconds. Under 350 ms is a dot. Longer is a dash."""
    data = exchange("LISTEN")
    if data == "NONE":
        return "No taps detected. Try again after the light goes dark."
    if data == "INCOMPLETE":
        return "Button still pressed at timeout. Retry."
    times = [int(n) for n in data.split(",")]
    return "Press lengths in milliseconds: " + str(times)

if __name__ == "__main__":
    if len(sys.argv) == 1:
        for device in list_ports.comports():
            print(device.device, device.description)
        print("Run again with the board's /dev/cu... port as the argument.")
    else:
        port = sys.argv[1]
        if "--setup" in sys.argv:
            if exchange("PING") != "READY":
                raise RuntimeError("Unexpected board response")
            print(blink_morse("... --- ..."))
            entry = {"command": sys.executable, "args": [str(Path(__file__).resolve()), port]}
            print(json.dumps({"mcpServers": {"classroom-morse": entry}}, indent=2))
        else:
            server.run(transport="stdio")
