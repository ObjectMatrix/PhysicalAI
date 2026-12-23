CLAUDE AND THE SECRET LETTER | 30-minute lab for ages 10-12
Teacher setup before class
Use Claude Desktop on a Mac with internet, Python 3.11 or 3.12, Thonny
and a classic ESP32 running MicroPython with USB serial. No API key needed.
Unplug before wiring. GPIO2 -> 330 ohm resistor -> LED long leg.
LED short leg -> GND. Connect GPIO4 and GND to two button terminals
that connect ONLY while pressed. Use the external button, not BOOT.
Save any existing main.py to your Mac first. Save this main.py on the
board in Thonny, quit Thonny completely and press EN. Keep USB attached.

Move this folder to your Mac home folder. Open Terminal and run:
cd ~/Claude_ESP32
python3 -m venv .venv
.venv/bin/python -m pip install "mcp>=1.9,<2" pyserial
.venv/bin/python bridge.py

Find the /dev/cu... port that disappears when you unplug the ESP32.
Reconnect and use the actual port instead of PORT in the command below.
.venv/bin/python bridge.py PORT --setup

Look for SOS on the LED. Copy only the printed JSON from { to }.
Quit Claude Desktop. In Finder press Shift-Command-G and open
~/Library/Application Support/Claude/
Open claude_desktop_config.json in a plain text editor, making a backup
first. If absent, create it as a plain text file with that exact name.
For a new or empty file paste the whole JSON. For an existing config,
merge the classroom-morse entry under mcpServers and keep all other
settings. Never create duplicate mcpServers keys. Restart Claude Desktop.
Leave the folder in place. Only approve the lab tools you intend to use.
If the USB port changes, repeat setup and update the entry. Close other
serial monitors. To remove, delete the classroom-morse entry and restart.

CLASS PLAN
5 min | Show SOS. Which part decides when each flash ends?
10 min | Ask Claude: Use blink_morse to secretly play one letter from
A, N, S, O. Do not reveal the answer until we guess. Repeat on request.
10 min | Tell the class: Wait for the one-second light to go OUT. Tap one
letter within six seconds. Aim for 0.2 s dots, 0.6 s dashes. Release fully.
Ask Claude: Call read_taps once. Show milliseconds, turn each press below
350 ms into a dot and each other press into a dash, then decode. If there
is no complete letter, tell us why. Never guess when there is no data.
5 min | Repeat a dot for 400 ms. Why might Claude hear a dash?
Key: A .-    N -.    S ...    O ---    E .    T -
Record each trial: intended letter | measured times | symbols | result
The 350 ms rule is our classroom choice. The ESP32 measures button time.
Claude interprets the measurements. The board cannot see its own LED.
If there are no taps, check the switch contacts. A continuously pressed
button usually means you used two permanently connected legs.
