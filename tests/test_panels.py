"""Tests for file panel widget."""

from pathlib import Path

import pytest

from file_manager import DirEntryView, PaneState
from file_manager.ui.panels import FilePanel


class TestFilePanelInitialization:
    """Test file panel initialization."""

    def test_panel_initializes_with_state(self):
        """Panel initializes with pane state."""
        state = PaneState(current_dir=Path("/tmp"))
        panel = FilePanel("left", state)

        assert panel.pane_name == "left"
        assert panel.state is state
        assert panel.current_path == "/tmp"

    def test_panel_starts_inactive(self):
        """Panel starts as inactive by default."""
        state = PaneState(current_dir=Path("/tmp"))
        panel = FilePanel("left", state)

        assert panel.is_active is False

    def test_panel_can_focus_is_false(self):
        """Panel doesn't capture keyboard focus."""
        state = PaneState(current_dir=Path("/tmp"))
        panel = FilePanel("left", state)

        assert panel.can_focus is False


class TestFilePanelCursorMovement:
    """Test cursor navigation in file panel."""

    def test_move_cursor_down_in_list(self):
        """Cursor moves down one position."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i}.txt",
                path=Path(f"/tmp/file{i}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(5)
        ]

        panel = FilePanel("left", state)
        initial_cursor = state.cursor_index

        panel.move_cursor_down()

        assert state.cursor_index == initial_cursor + 1

    def test_move_cursor_down_at_bottom(self):
        """Cursor stays at bottom when at last item."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name="file.txt",
                path=Path("/tmp/file.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
        ]
        state.cursor_index = 0  # Only one item

        panel = FilePanel("left", state)
        panel.move_cursor_down()

        # Should stay at 0
        assert state.cursor_index == 0

    def test_move_cursor_up_in_list(self):
        """Cursor moves up one position."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i}.txt",
                path=Path(f"/tmp/file{i}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(5)
        ]
        state.cursor_index = 2

        panel = FilePanel("left", state)
        panel.move_cursor_up()

        assert state.cursor_index == 1

    def test_move_cursor_up_at_top(self):
        """Cursor stays at top when at first item."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name="file.txt",
                path=Path("/tmp/file.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
        ]
        state.cursor_index = 0

        panel = FilePanel("left", state)
        panel.move_cursor_up()

        # Should stay at 0
        assert state.cursor_index == 0

    def test_move_cursor_with_empty_list(self):
        """Moving cursor in empty list doesn't crash."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = []

        panel = FilePanel("left", state)
        panel.move_cursor_down()  # Should not crash
        panel.move_cursor_up()  # Should not crash

        assert state.cursor_index == 0


class TestFilePanelJumpOperations:
    """Test jumping to top and bottom."""

    def test_jump_to_top(self):
        """Jump to first entry."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i}.txt",
                path=Path(f"/tmp/file{i}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(10)
        ]
        state.cursor_index = 5
        state.scroll_offset = 2

        panel = FilePanel("left", state)
        panel.jump_to_top()

        assert state.cursor_index == 0
        assert state.scroll_offset == 0

    def test_jump_to_bottom(self):
        """Jump to last entry."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i}.txt",
                path=Path(f"/tmp/file{i}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(10)
        ]
        state.cursor_index = 2

        panel = FilePanel("left", state)
        panel.jump_to_bottom()

        assert state.cursor_index == 9

    def test_jump_with_empty_list(self):
        """Jumping in empty list doesn't crash."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = []

        panel = FilePanel("left", state)
        panel.jump_to_top()  # Should not crash
        panel.jump_to_bottom()  # Should not crash

        assert state.cursor_index == 0


class TestFilePanelSelectedEntry:
    """Test getting selected entry."""

    def test_get_selected_entry_returns_current(self):
        """Get selected entry returns entry at cursor."""
        state = PaneState(current_dir=Path("/tmp"))
        entry1 = DirEntryView(
            name="file1.txt",
            path=Path("/tmp/file1.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )
        entry2 = DirEntryView(
            name="file2.txt",
            path=Path("/tmp/file2.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )
        state.entries = [entry1, entry2]
        state.cursor_index = 1

        panel = FilePanel("left", state)
        selected = panel.get_selected_entry()

        assert selected is entry2

    def test_get_selected_entry_with_empty_list(self):
        """Get selected entry returns None for empty list."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = []

        panel = FilePanel("left", state)
        selected = panel.get_selected_entry()

        assert selected is None


class TestFilePanelUpdateDisplay:
    """Test display update functionality."""

    def test_update_display_refreshes_path(self):
        """Update display refreshes current path."""
        state = PaneState(current_dir=Path("/tmp"))
        panel = FilePanel("left", state)

        # Change state path
        state.current_dir = Path("/home/user")

        panel.update_display()

        assert panel.current_path == "/home/user"

    def test_update_display_refreshes_cursor(self):
        """Update display refreshes cursor position."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i}.txt",
                path=Path(f"/tmp/file{i}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(5)
        ]
        panel = FilePanel("left", state)

        # Change cursor position
        state.cursor_index = 3

        panel.update_display()

        assert panel.cursor_index == 3


class TestFilePanelUseCases:
    """Test realistic file panel use cases."""

    def test_browsing_directory_with_keyboard(self):
        """Simulate browsing directory with keyboard navigation."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i:02d}.txt",
                path=Path(f"/tmp/file{i:02d}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024 * i,
                mtime=1234567890.0,
            )
            for i in range(20)
        ]

        panel = FilePanel("left", state)

        # User presses 'j' to move down several times
        for _ in range(5):
            panel.move_cursor_down()

        assert state.cursor_index == 5

        # User presses 'k' to move up
        panel.move_cursor_up()
        panel.move_cursor_up()

        assert state.cursor_index == 3

        # User presses 'G' to jump to bottom
        panel.jump_to_bottom()

        assert state.cursor_index == 19

        # User presses 'gg' to jump to top
        panel.jump_to_top()

        assert state.cursor_index == 0

    def test_active_vs_inactive_panel_display(self):
        """Test panel appearance changes when active/inactive."""
        state = PaneState(current_dir=Path("/tmp"))
        panel = FilePanel("left", state)

        # Initially inactive
        assert panel.is_active is False

        # Activate panel
        panel.is_active = True
        assert panel.is_active is True

        # Deactivate panel
        panel.is_active = False
        assert panel.is_active is False

    def test_navigating_to_parent_directory(self):
        """Test navigation to parent directory."""
        state = PaneState(current_dir=Path("/home/user/documents"))
        state.entries = [
            DirEntryView(
                name="..",
                path=Path("/home/user/documents/.."),
                is_dir=True,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=0,
                mtime=1234567890.0,
            ),
            DirEntryView(
                name="file.txt",
                path=Path("/home/user/documents/file.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            ),
        ]

        panel = FilePanel("left", state)

        # Get selected entry (should be ..)
        selected = panel.get_selected_entry()
        assert selected is not None
        assert selected.name == ".."

    def test_selecting_directory_for_navigation(self):
        """Test selecting directory entry."""
        state = PaneState(current_dir=Path("/tmp"))
        dir_entry = DirEntryView(
            name="subdir",
            path=Path("/tmp/subdir"),
            is_dir=True,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )
        file_entry = DirEntryView(
            name="file.txt",
            path=Path("/tmp/file.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )
        state.entries = [dir_entry, file_entry]

        panel = FilePanel("left", state)

        # Select directory
        selected = panel.get_selected_entry()
        assert selected is dir_entry
        assert selected.is_dir

        # Move to file
        panel.move_cursor_down()
        selected = panel.get_selected_entry()
        assert selected is file_entry
        assert not selected.is_dir

    def test_scrolling_through_long_list(self):
        """Test scrolling behavior in long file list."""
        state = PaneState(current_dir=Path("/tmp"))
        state.entries = [
            DirEntryView(
                name=f"file{i:03d}.txt",
                path=Path(f"/tmp/file{i:03d}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=1024,
                mtime=1234567890.0,
            )
            for i in range(100)
        ]

        panel = FilePanel("left", state)

        # Move cursor to middle
        for _ in range(50):
            panel.move_cursor_down()

        assert state.cursor_index == 50

        # Jump to bottom
        panel.jump_to_bottom()
        assert state.cursor_index == 99

        # Jump back to top
        panel.jump_to_top()
        assert state.cursor_index == 0
        assert state.scroll_offset == 0

    def test_empty_directory_display(self):
        """Test panel display with empty directory."""
        state = PaneState(current_dir=Path("/tmp/empty"))
        state.entries = []

        panel = FilePanel("left", state)

        # Should not crash when rendering empty directory
        selected = panel.get_selected_entry()
        assert selected is None

    def test_panel_name_display(self):
        """Test left vs right panel display."""
        left_state = PaneState(current_dir=Path("/tmp/left"))
        left_panel = FilePanel("left", left_state)

        right_state = PaneState(current_dir=Path("/tmp/right"))
        right_panel = FilePanel("right", right_state)

        assert left_panel.pane_name == "left"
        assert right_panel.pane_name == "right"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
