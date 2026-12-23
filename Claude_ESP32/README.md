# Claude and the Secret Letter

---
### Requirements

* **Computer:** Mac with internet access, **Claude Desktop**, **Python 3.11 or 3.12**, and **Thonny** (no API key needed)
* **Hardware:** Classic **ESP32** running MicroPython with USB serial, an LED, a 330 ohm resistor, a momentary push button, and jumper wires

### 1. Wiring

Unplug the ESP32 before wiring:

* **LED:** `GPIO2` → `330 ohm resistor` → LED long leg (anode). Connect the LED short leg (cathode) → `GND`.
* **Button:** Connect `GPIO4` and `GND` to two button terminals that connect **only while pressed**. Use the external button, not the onboard `BOOT` button.

### 2. Flash the Board

1. Save any existing `main.py` on the board to your Mac first.
2. Save the lab's `main.py` onto the ESP32 using Thonny.
3. Quit Thonny completely, press **EN** on the board, and keep the USB cable attached.

### 3. Install the Mac Bridge

Move this folder to your Mac home folder, then open **Terminal** and run:

```bash
cd ~/Claude_ESP32
python3 -m venv .venv
.venv/bin/python -m pip install "mcp>=1.9,<2" pyserial
.venv/bin/python bridge.py
```

Find the `/dev/cu...` port that disappears when you unplug the ESP32. Reconnect the board, then replace `PORT` with your actual port and run:

```bash
.venv/bin/python bridge.py PORT --setup
```

Watch for **SOS** (`... --- ...`) on the LED. Copy only the printed JSON from `{` to `}`.

### 4. Configure Claude Desktop

1. Quit Claude Desktop completely.
2. In Finder, press **Shift + Command + G** and open:

   ```text
   ~/Library/Application Support/Claude/
   ```
3. Open `claude_desktop_config.json` in a plain text editor (make a backup first). If the file does not exist, create a plain text file with that exact name.
   * **New or empty file:** Paste the entire copied JSON.
   * **Existing config:** Merge the `classroom-morse` entry under `mcpServers` and keep all other settings. Never create duplicate `mcpServers` keys.
4. Restart Claude Desktop and leave the `Claude_ESP32` folder in place.

> **Notes & Maintenance**
>
> * Only approve the lab tools you intend to use.
> * Close all other serial monitors (such as Thonny).
> * If the USB port changes, repeat the `--setup` step and update the config entry.
> * To remove the integration, delete the `classroom-morse` entry and restart Claude Desktop.

---

## Class Plan (30 Minutes)

| Time | Activity |
| :--- | :--- |
| **5 min** | **Warm-up:** Show SOS on the LED. Ask: *Which part decides when each flash ends?* |
| **10 min** | **Guess the Secret Letter:** Ask Claude: *"Use `blink_morse` to secretly play one letter from A, N, S, O. Do not reveal the answer until we guess. Repeat on request."* |
| **10 min** | **Send a Letter Back:** Tell the class: *Wait for the one-second light to go OUT. Tap one letter within six seconds. Aim for 0.2 s dots and 0.6 s dashes. Release fully.*<br>Ask Claude: *"Call `read_taps` once. Show milliseconds, turn each press below 350 ms into a dot and each other press into a dash, then decode. If there is no complete letter, tell us why. Never guess when there is no data."* |
| **5 min** | **Wrap-up Experiment:** Repeat a dot held for **400 ms**. Ask: *Why might Claude hear a dash?* |

### Morse Key

| Letter | Morse |
| :---: | :---: |
| **A** | `.-` |
| **N** | `-.` |
| **S** | `...` |
| **O** | `---` |
| **E** | `.` |
| **T** | `-` |

### Trial Log Template

Record each trial on the board or a worksheet:

| Intended Letter | Measured Times (ms) | Symbols | Result |
| :--- | :--- | :--- | :--- |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |

---

## How It Works & Troubleshooting

* **How roles split:** The **350 ms rule** is a classroom choice. The **ESP32** measures button press time. **Claude** interprets the measurements. The board cannot see its own LED.
* **No taps detected:** Check the switch contacts.
* **Button stuck / continuously pressed:** You likely wired two permanently connected legs on the push button. Switch to a pair of legs that only connect when pressed.
