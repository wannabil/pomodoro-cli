#!/usr/bin/env python3
"""Pomodoro Timer CLI - Visual terminal-based Pomodoro timer."""

import time
import threading
import sys
import subprocess
import platform
from typing import Optional, Dict, Tuple
from session import SessionTracker, SessionType
from display import DisplayManager


class PomodoroTimer:
    """Main Pomodoro timer class."""
    
    # Standard Pomodoro durations in seconds
    WORK_DURATION = 25 * 60
    SHORT_BREAK_DURATION = 5 * 60
    LONG_BREAK_DURATION = 15 * 60
    TEST_MODE_DURATION = 5
    
    def __init__(self, test_mode: bool = True):
        """Initialize the Pomodoro timer."""
        self.session_tracker = SessionTracker()
        self.display = DisplayManager()
        self.test_mode = test_mode
        
        # Timer state
        self.remaining_seconds = 0
        self.total_seconds = 0
        self.is_running = False
        self.is_paused = False
        self.should_quit = False
        self.waiting_for_continue = False
        
        # Threads
        self.timer_thread: Optional[threading.Thread] = None
        self.continue_event = threading.Event()
        
    def get_duration_for_session(self, session_type: SessionType) -> int:
        """Get duration in seconds for a session type."""
        duration_map = {
            SessionType.WORK: self._get_work_duration(),
            SessionType.SHORT_BREAK: self.SHORT_BREAK_DURATION,
            SessionType.LONG_BREAK: self.LONG_BREAK_DURATION,
        }
        return duration_map.get(session_type, 0)
    
    def _get_work_duration(self) -> int:
        """Get work session duration (5 seconds in test mode for first session)."""
        if self.test_mode and self.session_tracker.completed_work_sessions == 0:
            return self.TEST_MODE_DURATION
        return self.WORK_DURATION
        
    def start_session(self, session_type: SessionType) -> None:
        """Start a new session."""
        duration = self.get_duration_for_session(session_type)
        self.total_seconds = duration
        self.remaining_seconds = duration
        self.is_paused = False
        
        # Update session tracker
        session_starters = {
            SessionType.WORK: self.session_tracker.start_work_session,
            SessionType.SHORT_BREAK: self.session_tracker.start_short_break,
            SessionType.LONG_BREAK: self.session_tracker.start_long_break,
        }
        session_starters[session_type]()
            
    def countdown(self) -> None:
        """Timer countdown loop running in separate thread."""
        while not self.should_quit:
            if self.is_running and not self.is_paused:
                if self.remaining_seconds > 0:
                    self.remaining_seconds -= 1
                    self.update_display()
                    time.sleep(1)
                else:
                    self.complete_session()
            else:
                time.sleep(0.1)
                
    def complete_session(self) -> None:
        """Handle session completion."""
        self.is_running = False
        self.session_tracker.complete_current_session()
        
        # Prepare completion info
        session_name = self.display.get_session_name(self.session_tracker.current_session_type)
        next_type = self.session_tracker.get_next_session_type()
        next_session_name = self.display.get_session_name(next_type)
        
        # Send notification and show completion screen
        self._notify_completion(session_name, next_session_name)
        self._show_completion_screen(session_name, next_session_name)
        
        # Wait for user to continue
        self._wait_for_continue()
        
        # Start next session if not quitting
        if not self.should_quit:
            self.start_session(next_type)
            self.is_running = True
            self.update_display()
    
    def _notify_completion(self, session_name: str, next_session_name: str) -> None:
        """Send system notification about session completion."""
        title = "Pomodoro Timer"
        message = f"{session_name} completed! Next: {next_session_name}. Type 'continue' or 'c' to start next session"
        self.send_notification(title, message)
        time.sleep(0.5)  # Small delay to ensure notification is sent
    
    def _show_completion_screen(self, session_name: str, next_session_name: str) -> None:
        """Display completion screen with next session info."""
        completion_msg = f"{session_name} completed!"
        
        self.display.clear_screen()
        self.display.display_message(completion_msg, "green")
        self.display.display_message(f"\nNext session: {next_session_name}", "cyan")
        self.display.display_message("\n[bold yellow]Type 'continue' or 'c' to start next session[/bold yellow]")
        self.display.display_message("[dim]Commands: continue/c | quit/q[/dim]\n")
    
    def _wait_for_continue(self) -> None:
        """Wait for user to type continue command."""
        self.waiting_for_continue = True
        self.continue_event.clear()
        
        while self.waiting_for_continue and not self.should_quit:
            time.sleep(0.1)
        
    def update_display(self) -> None:
        """Update the display with current timer state."""
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        session_count = self.session_tracker.get_session_count()
        
        self.display.display(
            minutes=minutes,
            seconds=seconds,
            session_type=self.session_tracker.current_session_type,
            session_count=session_count,
            is_paused=self.is_paused,
            total_seconds=self.total_seconds
        )
        
    def pause_resume(self) -> None:
        """Toggle pause/resume state."""
        if self.is_running:
            self.is_paused = not self.is_paused
            self.update_display()
            
    def skip(self) -> None:
        """Skip current session and move to next."""
        if self.is_running:
            # Set remaining seconds to 0 so countdown thread will complete the session
            self.remaining_seconds = 0
            
    def quit(self) -> None:
        """Quit the timer."""
        self.should_quit = True
        self.is_running = False
        
    def send_notification(self, title: str, message: str) -> None:
        """Send a system notification (cross-platform)."""
        system = platform.system()
        
        notification_handlers = {
            "Darwin": self._send_macos_notification,
            "Linux": self._send_linux_notification,
            "Windows": self._send_windows_notification,
        }
        
        handler = notification_handlers.get(system, self._send_fallback_notification)
        handler(title, message)
    
    def _send_macos_notification(self, title: str, message: str) -> None:
        """Send notification on macOS using osascript."""
        single_line_message = message.replace('\n', ' - ').replace('"', '\\"')
        escaped_title = title.replace('"', '\\"')
        script = f'display notification "{single_line_message}" with title "{escaped_title}" sound name "Glass"'
        
        try:
            result = subprocess.run(
                ["osascript", "-e", script],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode != 0 and result.stderr:
                print(f"Notification error: {result.stderr}", file=sys.stderr)
                self._send_fallback_notification(title, message)
        except (subprocess.TimeoutExpired, Exception):
            self._send_fallback_notification(title, message)
    
    def _send_linux_notification(self, title: str, message: str) -> None:
        """Send notification on Linux using notify-send."""
        try:
            subprocess.run(
                ["notify-send", title, message],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        except (FileNotFoundError, subprocess.TimeoutExpired):
            self._send_fallback_notification(title, message)
    
    def _send_windows_notification(self, title: str, message: str) -> None:
        """Send notification on Windows using PowerShell."""
        try:
            escaped_title = self._escape_xml(title)
            escaped_message = self._escape_xml(message).replace('\n', '&#10;')
            
            ps_script = f'''
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = Windows.UI.Notifications]::CreateToastNotifier("Pomodoro Timer").Show([Windows.UI.Notifications.ToastNotification]::new([Windows.Data.Xml.Dom.XmlDocument]::new().LoadXml('<toast><visual><binding template="ToastText02"><text id="1">{escaped_title}</text><text id="2">{escaped_message}</text></binding></visual></toast>')))
'''
            subprocess.run(
                ["powershell", "-Command", ps_script],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=5
            )
        except Exception:
            self._send_fallback_notification(title, message)
    
    def _escape_xml(self, text: str) -> str:
        """Escape special characters for XML."""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;'))
    
    def _send_fallback_notification(self, title: str, message: str) -> None:
        """Fallback: print notification to terminal."""
        print(f"\n[{title}] {message}")
        
    def input_handler(self) -> None:
        """Handle user input commands in a separate thread."""
        command_map = {
            ('pause', 'p', 'resume', 'r'): self._handle_pause_resume,
            ('skip', 's'): self._handle_skip,
            ('continue', 'c', 'next', 'n'): self._handle_continue,
            ('quit', 'q', 'exit'): self._handle_quit,
        }
        
        while not self.should_quit:
            try:
                command = input().strip().lower()
                
                # Find matching command handler
                for commands, handler in command_map.items():
                    if command in commands:
                        handler()
                        break
                        
            except (EOFError, KeyboardInterrupt):
                self.quit()
                break
    
    def _handle_pause_resume(self) -> None:
        """Handle pause/resume command."""
        if not self.waiting_for_continue:
            self.pause_resume()
    
    def _handle_skip(self) -> None:
        """Handle skip command."""
        if not self.waiting_for_continue:
            self.skip()
    
    def _handle_continue(self) -> None:
        """Handle continue command."""
        if self.waiting_for_continue:
            self.waiting_for_continue = False
            self.continue_event.set()
    
    def _handle_quit(self) -> None:
        """Handle quit command."""
        self.quit()
                
    def run(self) -> None:
        """Run the Pomodoro timer."""
        # Initialize first session
        self.start_session(SessionType.WORK)
        self.is_running = True
        
        # Start background threads
        self.timer_thread = threading.Thread(target=self.countdown, daemon=True)
        self.timer_thread.start()
        
        input_thread = threading.Thread(target=self.input_handler, daemon=True)
        input_thread.start()
        
        # Initial display
        self.update_display()
        
        # Main loop
        try:
            while not self.should_quit:
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.quit()
            
        # Cleanup
        self.display.clear_screen()
        self.display.display_message("Pomodoro timer stopped. Good work!", "cyan")


def main():
    """Main entry point."""
    timer = PomodoroTimer(test_mode=True)
    timer.run()


if __name__ == "__main__":
    main()
