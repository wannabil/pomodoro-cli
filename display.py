"""Visual display management for Pomodoro timer."""

import os
import sys
from typing import Optional
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.align import Align
from session import SessionType


class DisplayManager:
    """Manages terminal display and ASCII art rendering."""
    
    # ASCII art digits 0-9 and colon (7 lines tall)
    ASCII_DIGITS = {
        '0': [" ████ ", "█    █", "█    █", "█    █", "█    █", "█    █", " ████ "],
        '1': ["  ██  ", " ███  ", "  ██  ", "  ██  ", "  ██  ", "  ██  ", "██████"],
        '2': [" ████ ", "█    █", "     █", " ████ ", "█     ", "█     ", "██████"],
        '3': [" ████ ", "█    █", "     █", " ████ ", "     █", "█    █", " ████ "],
        '4': ["█    █", "█    █", "█    █", "██████", "     █", "     █", "     █"],
        '5': ["██████", "█     ", "█     ", " ████ ", "     █", "█    █", " ████ "],
        '6': [" ████ ", "█     ", "█     ", "█████ ", "█    █", "█    █", " ████ "],
        '7': ["██████", "     █", "    █ ", "   █  ", "  █   ", " █    ", "█     "],
        '8': [" ████ ", "█    █", "█    █", " ████ ", "█    █", "█    █", " ████ "],
        '9': [" ████ ", "█    █", "█    █", " █████", "     █", "     █", " ████ "],
        ':': ["     ", "  █  ", "     ", "     ", "     ", "  █  ", "     "],
        ' ': ["   ", "   ", "   ", "   ", "   ", "   ", "   "],
    }
    
    # Session color mapping
    SESSION_COLORS = {
        SessionType.WORK: "red",
        SessionType.SHORT_BREAK: "green",
        SessionType.LONG_BREAK: "blue",
    }
    
    # Session name mapping
    SESSION_NAMES = {
        SessionType.WORK: "WORK SESSION",
        SessionType.SHORT_BREAK: "SHORT BREAK",
        SessionType.LONG_BREAK: "LONG BREAK",
    }
    
    CHAR_SPACING = "  "  # Spacing between ASCII characters
    PROGRESS_BAR_WIDTH = 50
    
    def __init__(self):
        """Initialize display manager."""
        self.console = Console()
        self._first_display = True
        
    def clear_screen(self) -> None:
        """Clear the terminal screen."""
        os.system('clear' if os.name != 'nt' else 'cls')
        
    def render_ascii_time(self, minutes: int, seconds: int, color: str = "white") -> str:
        """Render time as ASCII art."""
        time_str = f"{minutes:02d}:{seconds:02d}"
        lines = [""] * 7
        
        for idx, char in enumerate(time_str):
            # Get ASCII art for character
            char_lines = self.ASCII_DIGITS.get(char, self.ASCII_DIGITS[' '])
            for i, line in enumerate(char_lines):
                lines[i] += line
            
            # Add spacing between characters (except last)
            if idx < len(time_str) - 1:
                for i in range(7):
                    lines[i] += self.CHAR_SPACING
                    
        return "\n".join(lines)
        
    def get_session_color(self, session_type: Optional[SessionType]) -> str:
        """Get color for session type."""
        return self.SESSION_COLORS.get(session_type, "white")
        
    def get_session_name(self, session_type: Optional[SessionType]) -> str:
        """Get display name for session type."""
        return self.SESSION_NAMES.get(session_type, "READY")
        
    def render_progress_bar(self, elapsed_seconds: int, total_seconds: int) -> str:
        """Render a progress bar."""
        if total_seconds == 0:
            return "█" * self.PROGRESS_BAR_WIDTH
            
        progress = min(elapsed_seconds / total_seconds, 1.0)
        filled = int(progress * self.PROGRESS_BAR_WIDTH)
        empty = self.PROGRESS_BAR_WIDTH - filled
        
        return "█" * filled + "░" * empty
        
    def display(self, minutes: int, seconds: int, session_type: Optional[SessionType],
                session_count: int, is_paused: bool = False, 
                total_seconds: Optional[int] = None) -> None:
        """Display the complete Pomodoro timer interface."""
        # Clear or reset screen position
        if self._first_display:
            self.clear_screen()
            self._first_display = False
        else:
            sys.stdout.write("\033[H")  # Move cursor to top
        
        color = self.get_session_color(session_type)
        session_name = self.get_session_name(session_type)
        
        # Render components
        ascii_time = self.render_ascii_time(minutes, seconds, color)
        time_text = Text(ascii_time, style=color)
        
        status_text = self._build_status_text(session_name, session_count, is_paused)
        status_panel = Panel(
            Align.center(Text(status_text, style=f"bold {color}")),
            border_style=color
        )
        
        progress_text = self._build_progress_text(minutes, seconds, total_seconds, color)
        
        # Display all components
        self.console.print("\n")
        self.console.print(Align.center(time_text))
        self.console.print("\n")
        self.console.print(status_panel)
        if progress_text:
            self.console.print(Align.center(progress_text))
        self.console.print(Align.center("\n[dim]Commands: pause/p | skip/s | quit/q[/dim]"))
        self.console.print("[bold cyan]>[/bold cyan] ", end="")
        sys.stdout.flush()
    
    def _build_status_text(self, session_name: str, session_count: int, is_paused: bool) -> str:
        """Build status text with session info."""
        status = f"{session_name} - Session #{session_count}"
        if is_paused:
            status += " [PAUSED]"
        return status
    
    def _build_progress_text(self, minutes: int, seconds: int, 
                            total_seconds: Optional[int], color: str) -> str:
        """Build progress bar text."""
        if not total_seconds:
            return ""
            
        elapsed = total_seconds - (minutes * 60 + seconds)
        progress_bar = self.render_progress_bar(elapsed, total_seconds)
        percentage = int((elapsed / total_seconds) * 100)
        
        return f"\n[{color}]{progress_bar}[/{color}] {percentage}%"
        
    def display_message(self, message: str, color: str = "yellow") -> None:
        """Display a message."""
        self.console.print(f"\n[{color}]{message}[/{color}]")
