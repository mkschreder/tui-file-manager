"""Tests for clipboard operations."""

from pathlib import Path

import pytest

from file_manager import ClipboardMode, ClipboardState
from file_manager.core.clipboard import Clipboard


class TestClipboardYankOperations:
    """Test clipboard yank (copy) operations."""

    def test_yank_sets_mode_to_yank(self):
        """Yanking files sets clipboard mode to YANK."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.yank([Path("/tmp/file1.txt")])

        assert clipboard.get_mode() == ClipboardMode.YANK
        assert clipboard.is_yank_mode()
        assert not clipboard.is_cut_mode()

    def test_yank_stores_single_file(self):
        """Yanking a single file stores it in clipboard."""
        state = ClipboardState()
        clipboard = Clipboard(state)
        test_path = Path("/tmp/test.txt")

        clipboard.yank([test_path])

        items = clipboard.get_items()
        assert len(items) == 1
        assert items[0] == test_path
        assert not clipboard.is_empty()

    def test_yank_stores_multiple_files(self):
        """Yanking multiple files stores all of them."""
        state = ClipboardState()
        clipboard = Clipboard(state)
        test_paths = [
            Path("/tmp/file1.txt"),
            Path("/tmp/file2.txt"),
            Path("/tmp/dir1"),
        ]

        clipboard.yank(test_paths)

        items = clipboard.get_items()
        assert len(items) == 3
        assert all(path in items for path in test_paths)

    def test_yank_replaces_previous_content(self):
        """Yanking new files replaces previous clipboard content."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # First yank
        clipboard.yank([Path("/tmp/old.txt")])
        # Second yank
        clipboard.yank([Path("/tmp/new.txt")])

        items = clipboard.get_items()
        assert len(items) == 1
        assert items[0] == Path("/tmp/new.txt")


class TestClipboardCutOperations:
    """Test clipboard cut (move) operations."""

    def test_cut_sets_mode_to_cut(self):
        """Cutting files sets clipboard mode to CUT."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.cut([Path("/tmp/file1.txt")])

        assert clipboard.get_mode() == ClipboardMode.CUT
        assert clipboard.is_cut_mode()
        assert not clipboard.is_yank_mode()

    def test_cut_stores_single_file(self):
        """Cutting a single file stores it in clipboard."""
        state = ClipboardState()
        clipboard = Clipboard(state)
        test_path = Path("/tmp/test.txt")

        clipboard.cut([test_path])

        items = clipboard.get_items()
        assert len(items) == 1
        assert items[0] == test_path
        assert not clipboard.is_empty()

    def test_cut_stores_multiple_files(self):
        """Cutting multiple files stores all of them."""
        state = ClipboardState()
        clipboard = Clipboard(state)
        test_paths = [
            Path("/tmp/file1.txt"),
            Path("/tmp/file2.txt"),
            Path("/tmp/dir1"),
        ]

        clipboard.cut(test_paths)

        items = clipboard.get_items()
        assert len(items) == 3
        assert all(path in items for path in test_paths)

    def test_cut_replaces_yanked_content(self):
        """Cutting new files replaces previously yanked content."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # First yank
        clipboard.yank([Path("/tmp/yanked.txt")])
        assert clipboard.is_yank_mode()

        # Then cut
        clipboard.cut([Path("/tmp/cut.txt")])

        assert clipboard.is_cut_mode()
        items = clipboard.get_items()
        assert len(items) == 1
        assert items[0] == Path("/tmp/cut.txt")


class TestClipboardClearOperations:
    """Test clipboard clear operations."""

    def test_clear_empties_clipboard(self):
        """Clearing clipboard removes all items."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.yank([Path("/tmp/file.txt")])
        assert not clipboard.is_empty()

        clipboard.clear()

        assert clipboard.is_empty()
        assert len(clipboard.get_items()) == 0

    def test_clear_resets_mode(self):
        """Clearing clipboard resets mode to NONE."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.cut([Path("/tmp/file.txt")])
        assert clipboard.is_cut_mode()

        clipboard.clear()

        assert clipboard.get_mode() == ClipboardMode.NONE
        assert not clipboard.is_cut_mode()
        assert not clipboard.is_yank_mode()

    def test_clear_on_empty_clipboard(self):
        """Clearing an empty clipboard is safe."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.clear()

        assert clipboard.is_empty()
        assert clipboard.get_mode() == ClipboardMode.NONE


class TestClipboardStateChecks:
    """Test clipboard state checking methods."""

    def test_is_empty_on_new_clipboard(self):
        """New clipboard is empty."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        assert clipboard.is_empty()

    def test_is_empty_after_adding_items(self):
        """Clipboard with items is not empty."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        clipboard.yank([Path("/tmp/file.txt")])

        assert not clipboard.is_empty()

    def test_mode_checks_on_new_clipboard(self):
        """New clipboard has NONE mode."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        assert clipboard.get_mode() == ClipboardMode.NONE
        assert not clipboard.is_yank_mode()
        assert not clipboard.is_cut_mode()

    def test_get_items_returns_copy(self):
        """get_items returns a copy, not the internal list."""
        state = ClipboardState()
        clipboard = Clipboard(state)
        test_path = Path("/tmp/file.txt")

        clipboard.yank([test_path])
        items = clipboard.get_items()
        items.append(Path("/tmp/another.txt"))

        # Original clipboard should not be affected
        assert len(clipboard.get_items()) == 1


class TestClipboardUseCases:
    """Test realistic clipboard use cases."""

    def test_copy_paste_workflow(self):
        """Test typical copy-paste workflow."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # User copies files
        files = [Path("/home/user/doc.txt"), Path("/home/user/image.png")]
        clipboard.yank(files)

        # Check clipboard state for paste operation
        assert not clipboard.is_empty()
        assert clipboard.is_yank_mode()
        items = clipboard.get_items()
        assert len(items) == 2

        # After paste in yank mode, clipboard stays full
        assert not clipboard.is_empty()

    def test_cut_paste_workflow(self):
        """Test typical cut-paste workflow."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # User cuts files
        files = [Path("/home/user/old_doc.txt")]
        clipboard.cut(files)

        # Check clipboard state
        assert not clipboard.is_empty()
        assert clipboard.is_cut_mode()

        # After paste in cut mode, should clear clipboard
        clipboard.clear()
        assert clipboard.is_empty()

    def test_switching_between_yank_and_cut(self):
        """Test switching between yank and cut operations."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # Yank files
        clipboard.yank([Path("/tmp/file1.txt")])
        assert clipboard.is_yank_mode()

        # Cut different files
        clipboard.cut([Path("/tmp/file2.txt")])
        assert clipboard.is_cut_mode()
        assert not clipboard.is_yank_mode()

        # Previous yank content should be replaced
        items = clipboard.get_items()
        assert len(items) == 1
        assert items[0] == Path("/tmp/file2.txt")

    def test_empty_clipboard_paste_check(self):
        """Test checking if clipboard is empty before paste."""
        state = ClipboardState()
        clipboard = Clipboard(state)

        # User tries to paste without copying anything
        if clipboard.is_empty():
            # Should show error message
            pass
        else:
            # Should perform paste
            pytest.fail("Clipboard should be empty")

        assert clipboard.is_empty()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
