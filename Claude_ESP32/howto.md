# Connecting Claude AI to ESP32 Using MCP

## 1. Objective

The objective of this project is to connect Claude AI to an ESP32 microcontroller, allowing users to control physical electronic components through natural language commands.

For example, a user can ask Claude:

> Blink the LED three times.

Claude interprets the instruction, selects an appropriate tool, and sends a command to the ESP32 through a Python bridge running on the computer. The ESP32 executes the command and returns a confirmation.

---

## 2. System Architecture

<img width="1784" height="1284" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/438d4f88-b6c0-4a35-a4e1-540856c6b0fb" />


## 3. Components and Responsibilities

| Component | Responsibility |
|---|---|
| Claude AI | Understands natural language and selects an appropriate tool. |
| Claude Desktop | Manages communication with the MCP server. |
| MCP | Defines how AI applications discover and interact with external tools. |
| bridge.py | Translates tool requests into serial commands. |
| USB Cable | Carries commands and responses between the computer and ESP32. |
| main.py | Receives commands and controls electronic components. |
| ESP32 | Generates electrical signals through GPIO pins. |
| LED | Provides physical and visual output. |
| Push Button | Provides physical input. |

---

## 4. What is MCP?

MCP stands for **Model Context Protocol**.

It is a standardized communication protocol that allows AI applications to interact with external tools, applications, devices, and data sources.

In this project, MCP allows Claude to discover and execute Python functions exposed by `bridge.py`.

For example:

```python
blink_morse(pattern)
read_taps()
```

Claude determines which function to call based on the user's instructions.

The MCP server executes the requested function and returns the result.

### MCP Client and Server

| Role | Application |
|---|---|
| MCP Host | Claude Desktop |
| MCP Client | MCP connection managed by Claude Desktop |
| MCP Server | bridge.py |
| Hardware Controller | ESP32 running main.py |

---

## 5. Project Structure

The project consists of three primary files and a Python virtual environment.

```text
Claude_ESP32/
├── .venv/
├── bridge.py
├── main.py
└── README.txt
```

Claude Desktop also maintains a separate configuration file.

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

| File | Location | Purpose |
|---|---|---|
| claude_desktop_config.json | Mac | Configures the MCP server. |
| bridge.py | Mac | Connects Claude to ESP32. |
| main.py | ESP32 | Controls hardware using MicroPython. |
| .venv | Mac | Isolates Python dependencies. |

---

## 6. Communication Layers

The system uses three different communication mechanisms.

| Communication | Protocol or Mechanism |
|---|---|
| User ↔ Claude | Natural language |
| Claude Desktop ↔ bridge.py | MCP over standard input/output (stdio) |
| bridge.py ↔ ESP32 | USB Serial communication at 115200 baud |
| ESP32 ↔ Electronic Components | GPIO electrical signals |

Claude does not communicate directly with the GPIO pins. Each layer translates information into a format understood by the next layer.

---

## 7. How a Command Travels Through the System

### Step 1. User Provides an Instruction

The user enters a natural language command into Claude Desktop.

> Blink the LED three times.

Claude understands the user's intention and identifies the appropriate tool.

### Step 2. Claude Selects an MCP Tool

The Python bridge exposes functions using the MCP tool decorator.

A simplified example:

```python
@server.tool()
def blink_morse(pattern: str) -> str:
    """Blink the LED using a Morse code pattern."""

    return exchange("PLAY " + pattern)
```

Claude determines that three short flashes can be represented by three dots.

It requests the following function call:

```python
blink_morse("...")
```

The MCP client sends the tool request to the MCP server.

### Step 3. bridge.py Translates the Request

The Python bridge receives the function call and converts it into a serial command.

```text
PLAY ...
```

The `pyserial` library allows Python to communicate with the ESP32 through the USB serial port.

A simplified example:

```python
import serial

usb = serial.Serial(
    port="/dev/cu.usbserial-0001",
    baudrate=115200,
    timeout=2
)

command = "PLAY ..."

usb.write((command + "\n").encode("ascii"))
```

The newline character `\n` indicates the end of the command.

The ESP32 receives the command through its serial interface.

### Step 4. main.py Receives the Command

The ESP32 runs a MicroPython program called `main.py`.

This program continuously waits for incoming commands.

```python
import sys

while True:
    cmd = sys.stdin.readline().strip()

    if cmd == "PING":
        print("LAB:READY")

    elif cmd.startswith("PLAY "):
        flash(cmd[5:])
        print("LAB:DONE")

    elif cmd == "LISTEN":
        print("LAB:" + listen())
```

When the ESP32 receives:

```text
PLAY ...
```

It extracts the Morse code pattern:

```python
cmd[5:]
```

The result is:

```text
...
```

The ESP32 then calls:

```python
flash("...")
```

### Step 5. ESP32 Controls the Physical LED

The LED is connected to GPIO 2.

```python
from machine import Pin
from time import sleep_ms

led = Pin(2, Pin.OUT)
```

A simplified implementation of three short flashes:

```python
for i in range(3):
    led.on()
    sleep_ms(150)

    led.off()
    sleep_ms(150)
```

The ESP32 changes the electrical voltage of GPIO 2.

| Instruction | GPIO State | Approximate Voltage | LED |
|---|---|---|---|
| led.on() | HIGH | 3.3 V | ON |
| led.off() | LOW | 0 V | OFF |

The electrical current flows through the resistor and LED when the GPIO pin is HIGH.

The LED blinks three times.

### Step 6. ESP32 Returns a Confirmation

After executing the command, the ESP32 sends a response through the serial connection.

```python
print("LAB:DONE")
```

The Python bridge receives the response.

```python
response = usb.readline().decode().strip()
```

The bridge returns the execution result to Claude through MCP.

Claude can then inform the user that the command has completed.

This confirmation indicates that the ESP32 executed the program. Verifying that the LED physically illuminated would require observation or a light sensor.

---

## 8. Complete Command Execution Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude AI
    participant M as Claude Desktop
    participant B as bridge.py
    participant E as ESP32 main.py
    participant L as LED

    U->>C: Blink the LED three times
    C->>M: Request blink_morse("...")
    M->>B: MCP tool call
    B->>E: PLAY ...

    loop Three times
        E->>L: GPIO HIGH
        E->>L: GPIO LOW
    end

    E-->>B: LAB:DONE
    B-->>M: Execution successful
    M-->>C: Tool result
    C-->>U: Command completed
```

---

## 9. Serial Communication Protocol

The communication between `bridge.py` and `main.py` uses a simple text-based command protocol.

| Command | ESP32 Response | Purpose |
|---|---|---|
| PING | LAB:READY | Verify connectivity |
| PLAY ... | LAB:DONE | Three short flashes |
| PLAY --- | LAB:DONE | Three long flashes |
| PLAY ... --- ... | LAB:DONE | Transmit SOS |
| PLAY .- | LAB:DONE | Transmit letter A |
| LISTEN | LAB:180,600,190 | Return measured button durations |
| LISTEN | LAB:NONE | No button presses detected |
| LISTEN | LAB:INCOMPLETE | Button still pressed at timeout |
| Unknown command | LAB:INVALID | Invalid command |

### Morse Code Timing

| Symbol | Description | Duration |
|---|---|---|
| `.` | Dot | 150 ms |
| `-` | Dash | 450 ms |
| Gap between signals | LED OFF | 150 ms |
| Gap between letters | LED OFF | 450 ms |

---

## 10. Reverse Communication: ESP32 to Claude

The system also supports communication in the opposite direction.

A user can physically press a button connected to the ESP32 and ask Claude to interpret the input.

For example:

> Read my button presses and decode the Morse code letter.

### Communication Flow

```mermaid
flowchart TD
    A["User presses button"] --> B["GPIO 4"]
    B --> C["ESP32 measures press duration"]
    C --> D["180 ms, 600 ms, 190 ms"]
    D -->|"USB Serial"| E["bridge.py"]
    E -->|"MCP Tool Result"| F["Claude AI"]
    F --> G["Dot Dash Dot"]
    G --> H["Decoded Letter R"]
```

### Step 1. Claude Calls the Input Tool

```python
read_taps()
```

### Step 2. The Bridge Sends a Command

```text
LISTEN
```

### Step 3. ESP32 Measures Button Presses

The ESP32 activates the LED for one second to signal that recording is about to begin.

Once the LED turns off, the ESP32 records button presses for six seconds.

The button is connected to GPIO 4 using an internal pull-up resistor.

```python
button = Pin(4, Pin.IN, Pin.PULL_UP)
```

| Button State | GPIO Reading |
|---|---|
| Released | 1 |
| Pressed | 0 |

### Step 4. ESP32 Returns Measurements

Example response:

```text
LAB:180,600,190
```

### Step 5. Claude Interprets the Measurements

The project uses a threshold of 350 milliseconds to distinguish dots from dashes.

| Press | Duration | Interpretation |
|---|---:|---|
| First | 180 ms | Dot |
| Second | 600 ms | Dash |
| Third | 190 ms | Dot |

The resulting Morse code is:

```text
.-.
```

Claude identifies the corresponding letter as **R**.

---

## 11. Claude Desktop Configuration

Claude Desktop uses a JSON configuration file to identify and launch the MCP server.

### Configuration File Location

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

### Configuration Example

```json
{
  "mcpServers": {
    "classroom-morse": {
      "command": "/Users/asad/repos/Claude_ESP32/.venv/bin/python",
      "args": [
        "/Users/asad/repos/Claude_ESP32/bridge.py",
        "/dev/cu.usbserial-0001"
      ]
    }
  }
}
```

### Configuration Explanation

| Property | Purpose |
|---|---|
| mcpServers | Contains registered MCP servers. |
| classroom-morse | Name of the MCP server. |
| command | Python interpreter used to execute the bridge. |
| args | Arguments passed to the Python interpreter. |
| bridge.py | Python program implementing the MCP server. |
| /dev/cu.usbserial-0001 | USB serial address of the ESP32. |

When Claude Desktop starts the configured MCP server, it effectively executes the following command:

```bash
/Users/asad/repos/Claude_ESP32/.venv/bin/python \
/Users/asad/repos/Claude_ESP32/bridge.py \
/dev/cu.usbserial-0001
```

The bridge waits for MCP requests and opens the serial connection when a hardware command is requested.

---

## 12. Hardware Connections

| ESP32 Pin | Connected Component |
|---|---|
| GPIO 2 (D2) | 330 Ω resistor connected to LED anode |
| GND | LED cathode |
| GPIO 4 (D4) | Push button |
| GND | Other switching terminal of the push button |
| USB | Computer |

```mermaid
flowchart LR
    subgraph ESP32
        A["GPIO 2"]
        B["GPIO 4"]
        C["GND"]
    end

    A --> D["330 Ohm Resistor"]
    D --> E["LED"]
    E --> C

    B --- F["Push Button"]
    F --- C
```

---

## 13. Software Dependencies

### Computer

- Python 3.12
- Claude Desktop
- MCP Python SDK
- PySerial
- Thonny IDE

### ESP32

- MicroPython firmware
- machine module
- sys module
- time module

### Installation Commands

```bash
cd ~/repos/Claude_ESP32
```

Create a Python virtual environment:

```bash
python3.12 -m venv .venv
```

Install dependencies:

```bash
.venv/bin/python -m pip install "mcp>=1.9,<2" pyserial
```

Identify available serial ports:

```bash
.venv/bin/python bridge.py
```

Test communication and generate MCP configuration:

```bash
.venv/bin/python bridge.py /dev/cu.usbserial-0001 --setup
```

The setup command sends a connectivity check and an SOS pattern to the ESP32 before printing the configuration.

Close Thonny and other serial monitors before running the bridge.

---

## 14. Example Natural Language Commands

### Basic Commands

- Blink the LED three times.
- Send SOS using Morse code.
- Transmit the letter A.
- Send three long flashes.
- Transmit the word CAT.

### Intelligence-Based Commands

- Calculate 2 + 3 and blink the answer.
- Blink as many times as there are sides in a triangle.
- Count the letters in ROBOT and blink that many times.
- Transmit the chemical symbol for gold in Morse code.

### Interactive Commands

- Measure how long I press the button.
- Decode my button presses into a Morse code letter.
- Calculate the average duration of my button presses.
- Transmit a random Morse code letter and ask me to guess it.

---

## 15. Where Does Artificial Intelligence Fit In?

Consider the following instruction:

> Blink the LED as many times as there are sides in a pentagon.

The user has not explicitly specified the number of flashes.

Claude must determine that:

1. A pentagon has five sides.
2. The requested action is blinking an LED.
3. The appropriate tool is `blink_morse`.
4. Five short flashes can be represented by `.....`.

Claude requests:

```python
blink_morse(".....")
```

The bridge translates the request into:

```text
PLAY .....
```

The ESP32 executes five flashes.

The ESP32 does not need to understand geometry or natural language. Its responsibility is to execute the instructions it receives.

| Component | Responsibility |
|---|---|
| Claude AI | Reasoning and decision-making |
| MCP | Standardized tool communication |
| Python Bridge | Command translation |
| ESP32 | Hardware execution and measurement |
| Electronic Components | Physical interaction |

---

## 16. Future Extensions

The same architecture can be extended by adding new MCP tools, corresponding ESP32 commands, and the required hardware.

| Application | Hardware | Example Instruction |
|---|---|---|
| Brightness Control | LED with PWM | Set brightness to 50%. |
| Breathing LED | LED with PWM | Make the LED breathe slowly. |
| Temperature Monitoring | DHT22 | Measure the room temperature. |
| Distance Measurement | Ultrasonic sensor | Measure the distance to the nearest object. |
| Robotic Arm | Servo motors | Rotate the arm by 45 degrees. |
| Smart Gardening | Soil moisture sensor | Check whether the plant needs water. |
| Wireless Robotics | Two ESP32 boards | Send a command to a remote robot. |

For motorized systems, real-time control, movement limits and emergency stopping should be implemented locally on the microcontroller.

---

## 17. Summary

This project demonstrates how natural language can be translated into physical action through multiple layers of software and hardware.

```mermaid
flowchart TD
    A["Human Language"] --> B["AI Reasoning"]
    B --> C["MCP Tool Call"]
    C --> D["Python Function"]
    D --> E["USB Serial Command"]
    E --> F["MicroPython Instruction"]
    F --> G["Electrical Signal"]
    G --> H["Physical Action"]
```

**Claude determines what to do.**  
**The Python bridge translates the instruction.**  
**The ESP32 determines how to execute it.**  
**The electronic components produce the physical result.**<img width="1784" height="1284" alt="mermaid-diagram" src="https://github.com/user-attachments/assets/d68ffd88-8688-4f80-862e-607793d68820" />
