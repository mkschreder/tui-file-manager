"""Status bar widget displaying paths, counts, and system info."""

from datetime import datetime

from rich.text import Text
from textual.widgets import Static

from file_manager.utils.helpers import format_path_short, format_size


class StatusBar(Static):
    """Status bar showing directory info and system stats."""

    def __init__(self, **kwargs) -> None:
        super().__init__("", **kwargs)
        self.left_path = ""
        self.right_path = ""
        self.left_count = 0
        self.right_count = 0
        self.free_space = 0
        self.message = ""

    def update_paths(self, left: str, right: str) -> None:
        """Update pane paths."""
        self.left_path = left
        self.right_path = right
        self._refresh_display()

    def update_counts(self, left: int, right: int) -> None:
        """Update file counts."""
        self.left_count = left
        self.right_count = right
        self._refresh_display()

    def update_free_space(self, free_bytes: int) -> None:
        """Update free space display."""
        self.free_space = free_bytes
        self._refresh_display()

    def update_message(self, message: str) -> None:
        """Update status message."""
        self.message = message
        self._refresh_display()

    def _refresh_display(self) -> None:
        """Refresh the status bar display."""
        # Left side: paths
        left_text = Text()
        left_text.append("L: ", style="bold cyan")
        left_text.append(format_path_short(self.left_path, 25), style="dim")
        left_text.append(" | ", style="dim")
        left_text.append("R: ", style="bold cyan")
        left_text.append(format_path_short(self.right_path, 25), style="dim")

        # Center: message or counts
        center_text = Text()
        if self.message:
            center_text.append(" | ", style="dim")
            center_text.append(self.message, style="yellow")
        else:
            center_text.append(
                f" | Files: L={self.left_count} R={self.right_count}", style="dim"
            )

        # Right side: free space and time
        right_text = Text()
        right_text.append(" | ", style="dim")
        if self.free_space > 0:
            right_text.append(f"Free: {format_size(self.free_space)}", style="green")
            right_text.append(" | ", style="dim")
        right_text.append(datetime.now().strftime("%H:%M:%S"), style="dim")

        # Combine
        full_text = Text()
        full_text.append_text(left_text)
        full_text.append_text(center_text)
        full_text.append_text(right_text)

        self.update(full_text)
