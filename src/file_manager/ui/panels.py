"""Panel widgets for displaying directory contents."""

from pathlib import Path

from rich.console import RenderableType
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget

from file_manager import DirEntryView, PaneState
from file_manager.ui.file_list import render_file_list


class FilePanel(Widget):
    """A panel displaying a directory listing."""

    # Let this widget be focusable to receive key events
    can_focus = True

    # Reactive attributes
    is_active = reactive(False)
    current_path = reactive("")
    cursor_index = reactive(0)

    class DirectoryChanged(Message):
        """Message sent when directory changes."""

        def __init__(self, path: Path) -> None:
            super().__init__()
            self.path = path

    class FileSelected(Message):
        """Message sent when a file is selected (Enter pressed)."""

        def __init__(self, entry: DirEntryView) -> None:
            super().__init__()
            self.entry = entry

    def __init__(
        self,
        pane_name: str,
        state: PaneState,
        **kwargs,
    ) -> None:
        """
        Initialize the file panel.

        Args:
            pane_name: Name of the pane ("left" or "right")
            state: Pane state reference
            **kwargs: Additional keyword arguments for Widget
        """
        super().__init__(**kwargs)
        self.pane_name = pane_name
        self.state = state
        self.current_path = str(state.current_dir)

    def render(self) -> RenderableType:
        """Render the panel."""
        from rich.panel import Panel
        from rich.text import Text

        # Render header with path
        header = Text()
        header.append(f"[{self.pane_name}] ", style="bold")
        header.append(
            str(self.state.current_dir), style="cyan" if self.is_active else "dim"
        )

        # Calculate visible height (approximate)
        available_height = self.size.height - 2  # Account for border

        # Render file list
        content = render_file_list(
            entries=self.state.entries,
            cursor_index=self.state.cursor_index,
            scroll_offset=self.state.scroll_offset,
            height=available_height,
            active_pane=self.is_active,
        )

        # Create panel with border
        border_style = "cyan" if self.is_active else "dim"
        return Panel(
            content,
            title=header,
            border_style=border_style,
            padding=(0, 1),
        )

    def move_cursor_down(self) -> None:
        """Move cursor down one position."""
        if self.state.entries:
            self.state.cursor_index = min(
                self.state.cursor_index + 1, len(self.state.entries) - 1
            )
            self._update_scroll()
            self.refresh()

    def move_cursor_up(self) -> None:
        """Move cursor up one position."""
        if self.state.entries:
            self.state.cursor_index = max(self.state.cursor_index - 1, 0)
            self._update_scroll()
            self.refresh()

    def jump_to_top(self) -> None:
        """Jump to the first entry."""
        if self.state.entries:
            self.state.cursor_index = 0
            self.state.scroll_offset = 0
            self.refresh()

    def jump_to_bottom(self) -> None:
        """Jump to the last entry."""
        if self.state.entries:
            self.state.cursor_index = len(self.state.entries) - 1
            self._update_scroll()
            self.refresh()

    def get_selected_entry(self) -> DirEntryView | None:
        """Get the currently selected entry."""
        return self.state.get_selected_entry()

    def _update_scroll(self) -> None:
        """Update scroll offset to keep cursor visible."""
        available_height = max(1, self.size.height - 2)

        # Ensure cursor is visible in viewport
        if self.state.cursor_index < self.state.scroll_offset:
            self.state.scroll_offset = self.state.cursor_index
        elif self.state.cursor_index >= self.state.scroll_offset + available_height:
            self.state.scroll_offset = self.state.cursor_index - available_height + 1

    def update_display(self) -> None:
        """Refresh the panel display."""
        self.current_path = str(self.state.current_dir)
        self.cursor_index = self.state.cursor_index
        self.refresh()
