# Pomodoro CLI

A beautiful, visual terminal-based Pomodoro timer built with Python. Features ASCII art timer display, progress bars, and color-coded session states.

## Features

- **Visual Timer Display**: Large ASCII art numbers showing remaining time (MM:SS format)
- **Progress Visualization**: Progress bar showing completion percentage
- **Session Management**: Automatic transition between work, short break, and long break
- **Interactive Controls**: Terminal commands for pause/resume, skip, and quit
- **Color Coding**: Different colors for different session types (red for work, green for short break, blue for long break)
- **Session Counter**: Display current session number and break type

## Installation

1. Make sure you have Python 3.7+ installed:
   
   **macOS/Linux:**
   ```bash
   python3 --version
   ```
   
   **Windows:**
   ```cmd
   python --version
   ```
   If Python is not installed, download it from [python.org](https://www.python.org/downloads/)

2. Install dependencies:
   
   **On macOS, use `pip3`:**
   ```bash
   pip3 install -r requirements.txt
   ```
   
   If `pip3` is not found, try:
   ```bash
   python3 -m pip install -r requirements.txt
   ```
   
   Or install pip first:
   ```bash
   python3 -m ensurepip --upgrade
   python3 -m pip install -r requirements.txt
   ```
   
   **On Linux, use `pip3`:**
   ```bash
   pip3 install -r requirements.txt
   ```
   
   **On Windows:**
   
   Option 1: Using pip (recommended)
   ```cmd
   pip install -r requirements.txt
   ```
   
   Option 2: Using Python module
   ```cmd
   python -m pip install -r requirements.txt
   ```
   
   Option 3: Using virtual environment (recommended)
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
   

## Usage

**macOS/Linux:**
```bash
python3 pomodoro.py
```

Or make it executable:
```bash
chmod +x pomodoro.py
./pomodoro.py
```

**Windows:**

Option 1: Direct execution
```cmd
python pomodoro.py
```

Option 2: Using virtual environment (if you created one)
```cmd
venv\Scripts\activate
python pomodoro.py
```

Option 3: Double-click (if Python is associated with .py files)
- Simply double-click `pomodoro.py` in File Explorer

**Note for Windows users:**
- Make sure you're running the command in Command Prompt or PowerShell
- If you see "python is not recognized", try `py` instead:
  ```cmd
  py pomodoro.py
  ```
- Windows notifications require Windows 10 or later

## Commands

While the timer is running, type commands in the terminal:

- **`pause`** or **`p`** - Pause/Resume the timer
- **`skip`** or **`s`** - Skip current session and move to next
- **`continue`** or **`c`** - Continue to next session (after session completion)
- **`quit`** or **`q`** - Quit the timer
- **[Ctrl+C]** - Emergency quit

## Test Mode

By default, the first work session runs for **5 seconds** for testing purposes. When a session completes:
- A system notification will appear on your screen (works on macOS, Linux, and Windows)
- The timer will wait for you to type `continue` or `c` before starting the next session
- This allows you to take a break and manually start the next session when ready

## Platform Support

The Pomodoro timer works on:
- **macOS** - Full support with system notifications
- **Linux** - Full support (requires `notify-send`, usually pre-installed)
- **Windows** - Full support with Windows 10+ toast notifications

All platforms support the visual ASCII art timer and command-based controls.

### Windows-Specific Notes

- **Python Command**: On Windows, use `python` instead of `python3`. If that doesn't work, try `py`.
- **Notifications**: Requires Windows 10 or later. Notifications appear as toast notifications in the bottom-right corner.
- **Terminal**: Works best in PowerShell or Windows Terminal. Command Prompt also works but may have limited color support.
- **Virtual Environment**: Recommended to avoid conflicts with system Python installations.

### Notification Notes

- **macOS**: Notifications may not appear when screen recording is active (this is a macOS privacy feature). The timer will still display completion messages in the terminal.
- **Linux**: Requires `notify-send` to be installed (usually pre-installed on most distributions).
- **Windows**: Notifications require Windows 10 or later and may be blocked by Focus Assist settings.

## Pomodoro Technique

The timer follows the standard Pomodoro Technique:

- **Work Session**: 25 minutes
- **Short Break**: 5 minutes (after each work session)
- **Long Break**: 15 minutes (after every 4 work sessions)

The timer automatically transitions between sessions, so you can focus on your work without interruption.

## How It Works

1. Start with a 25-minute work session
2. After work session completes, take a 5-minute short break
3. After 4 work sessions, take a 15-minute long break
4. Repeat the cycle

## Requirements

- Python 3.7+
- `rich` - Terminal formatting and colors

## License

This project is open source and available for personal use.

