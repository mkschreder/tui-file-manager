"""File Manager - A TUI file manager with vim-style navigation."""

__version__ = "0.1.0"

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Literal


class ClipboardMode(Enum):
    """Clipboard operation mode."""

    NONE = "none"
    YANK = "yank"  # Copy mode
    CUT = "cut"  # Move mode


class JobStatus(Enum):
    """Status of a background job."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class DirEntryView:
    """View model for a directory entry."""

    name: str
    path: Path
    is_dir: bool
    is_symlink: bool = False
    is_executable: bool = False
    is_hidden: bool = False
    size: int = 0
    mtime: float = 0.0

    @property
    def display_name(self) -> str:
        """Get display name with directory indicator."""
        if self.is_dir:
            return f"{self.name}/"
        return self.name


@dataclass
class ClipboardState:
    """State of the clipboard."""

    mode: ClipboardMode = ClipboardMode.NONE
    items: list[Path] = field(default_factory=list)

    def clear(self) -> None:
        """Clear the clipboard."""
        self.mode = ClipboardMode.NONE
        self.items.clear()

    def is_empty(self) -> bool:
        """Check if clipboard is empty."""
        return self.mode == ClipboardMode.NONE or not self.items


@dataclass
class PaneState:
    """State of a single pane."""

    current_dir: Path
    entries: list[DirEntryView] = field(default_factory=list)
    cursor_index: int = 0
    scroll_offset: int = 0

    def get_selected_entry(self) -> DirEntryView | None:
        """Get the currently selected entry."""
        if 0 <= self.cursor_index < len(self.entries):
            return self.entries[self.cursor_index]
        return None

    def clamp_cursor(self) -> None:
        """Ensure cursor is within valid bounds."""
        if not self.entries:
            self.cursor_index = 0
        else:
            self.cursor_index = max(0, min(self.cursor_index, len(self.entries) - 1))


@dataclass
class Job:
    """Background job information."""

    job_id: str
    operation: str
    status: JobStatus = JobStatus.PENDING
    progress: float = 0.0
    current_file: str | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class AppState:
    """Global application state."""

    active_pane: Literal["left", "right"] = "left"
    left_pane: PaneState = field(
        default_factory=lambda: PaneState(current_dir=Path.cwd())
    )
    right_pane: PaneState = field(
        default_factory=lambda: PaneState(current_dir=Path.cwd())
    )
    clipboard: ClipboardState = field(default_factory=ClipboardState)
    jobs: dict[str, Job] = field(default_factory=dict)
    messages: list[str] = field(default_factory=list)
    confirm_enabled: bool = True

    def get_active_pane(self) -> PaneState:
        """Get the currently active pane."""
        return self.left_pane if self.active_pane == "left" else self.right_pane

    def get_inactive_pane(self) -> PaneState:
        """Get the currently inactive pane."""
        return self.right_pane if self.active_pane == "left" else self.left_pane

    def toggle_pane(self) -> None:
        """Switch active pane."""
        self.active_pane = "right" if self.active_pane == "left" else "left"

    def add_message(self, message: str) -> None:
        """Add a status message."""
        self.messages.append(message)
        # Keep only last 100 messages
        if len(self.messages) > 100:
            self.messages = self.messages[-100:]
