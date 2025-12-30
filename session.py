"""Session tracking and management for Pomodoro timer."""

from enum import Enum
from typing import Optional


class SessionType(Enum):
    """Types of Pomodoro sessions."""
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class SessionTracker:
    """Tracks Pomodoro sessions and manages session state."""
    
    def __init__(self, work_sessions_per_long_break: int = 4):
        """
        Initialize session tracker.
        
        Args:
            work_sessions_per_long_break: Number of work sessions before a long break
        """
        self.work_sessions_per_long_break = work_sessions_per_long_break
        self.completed_work_sessions = 0
        self.completed_break_sessions = 0
        self.current_session_type: Optional[SessionType] = None
        
    def start_work_session(self) -> None:
        """Start a new work session."""
        self.current_session_type = SessionType.WORK
        
    def start_short_break(self) -> None:
        """Start a short break session."""
        self.current_session_type = SessionType.SHORT_BREAK
        
    def start_long_break(self) -> None:
        """Start a long break session."""
        self.current_session_type = SessionType.LONG_BREAK
        
    def complete_current_session(self) -> None:
        """Mark the current session as completed."""
        if self.current_session_type == SessionType.WORK:
            self.completed_work_sessions += 1
        elif self.current_session_type in (SessionType.SHORT_BREAK, SessionType.LONG_BREAK):
            self.completed_break_sessions += 1
            
    def should_take_long_break(self) -> bool:
        """
        Check if it's time for a long break.
        
        Returns:
            True if completed work sessions is a multiple of work_sessions_per_long_break
        """
        return (self.completed_work_sessions > 0 and 
                self.completed_work_sessions % self.work_sessions_per_long_break == 0)
        
    def get_next_session_type(self) -> SessionType:
        """
        Determine the next session type based on current state.
        
        Returns:
            The next SessionType to start
        """
        if self.current_session_type is None:
            return SessionType.WORK
        elif self.current_session_type == SessionType.WORK:
            if self.should_take_long_break():
                return SessionType.LONG_BREAK
            else:
                return SessionType.SHORT_BREAK
        else:  # Currently on a break
            return SessionType.WORK
            
    def get_session_count(self) -> int:
        """
        Get the current work session count.
        
        Returns:
            Number of completed work sessions + 1 if currently in work session
        """
        if self.current_session_type == SessionType.WORK:
            return self.completed_work_sessions + 1
        return self.completed_work_sessions




