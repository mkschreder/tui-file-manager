"""Clipboard management for copy/cut/paste operations."""

from pathlib import Path

from file_manager import ClipboardMode, ClipboardState


class Clipboard:
    """Manages clipboard operations."""

    def __init__(self, state: ClipboardState):
        self.state = state

    def yank(self, paths: list[Path]) -> None:
        """Copy paths to clipboard."""
        self.state.mode = ClipboardMode.YANK
        self.state.items = list(paths)

    def cut(self, paths: list[Path]) -> None:
        """Cut paths to clipboard."""
        self.state.mode = ClipboardMode.CUT
        self.state.items = list(paths)

    def clear(self) -> None:
        """Clear clipboard."""
        self.state.clear()

    def get_items(self) -> list[Path]:
        """Get clipboard items."""
        return list(self.state.items)

    def get_mode(self) -> ClipboardMode:
        """Get clipboard mode."""
        return self.state.mode

    def is_empty(self) -> bool:
        """Check if clipboard is empty."""
        return self.state.is_empty()

    def is_cut_mode(self) -> bool:
        """Check if clipboard is in cut mode."""
        return self.state.mode == ClipboardMode.CUT

    def is_yank_mode(self) -> bool:
        """Check if clipboard is in yank mode."""
        return self.state.mode == ClipboardMode.YANK
