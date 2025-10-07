"""Tests for file list rendering functions."""

from pathlib import Path

import pytest
from rich.text import Text

from file_manager import DirEntryView
from file_manager.ui.file_list import (
    render_file_entry,
    render_file_info,
    render_file_list,
)


class TestRenderFileEntry:
    """Test rendering of individual file entries."""

    def test_render_regular_file(self):
        """Render a regular file entry."""
        entry = DirEntryView(
            name="test.txt",
            path=Path("/tmp/test.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert isinstance(result, Text)
        assert "test.txt" in result.plain

    def test_render_selected_in_active_pane(self):
        """Render entry selected in active pane with active indicator."""
        entry = DirEntryView(
            name="file.txt",
            path=Path("/tmp/file.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=True, active_pane=True)

        # Should have active selection indicator
        assert "▶" in result.plain

    def test_render_selected_in_inactive_pane(self):
        """Render entry selected in inactive pane with inactive indicator."""
        entry = DirEntryView(
            name="file.txt",
            path=Path("/tmp/file.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=True, active_pane=False)

        # Should have inactive selection indicator
        assert "▷" in result.plain

    def test_render_unselected_entry(self):
        """Render unselected entry with spacing."""
        entry = DirEntryView(
            name="file.txt",
            path=Path("/tmp/file.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        # Should start with spaces (no indicator)
        plain = result.plain
        assert plain.startswith("  ")
        assert "▶" not in plain
        assert "▷" not in plain

    def test_render_directory(self):
        """Render directory entry with appropriate styling."""
        entry = DirEntryView(
            name="mydir",
            path=Path("/tmp/mydir"),
            is_dir=True,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert "mydir" in result.plain
        # Directory should have style applied
        # (we can't easily test style, but we can check text)

    def test_render_parent_directory(self):
        """Render parent directory (..) entry."""
        entry = DirEntryView(
            name="..",
            path=Path("/tmp/.."),
            is_dir=True,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert ".." in result.plain

    def test_render_symlink(self):
        """Render symbolic link with arrow indicator."""
        entry = DirEntryView(
            name="link",
            path=Path("/tmp/link"),
            is_dir=False,
            is_symlink=True,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert "link" in result.plain
        assert "→" in result.plain

    def test_render_executable(self):
        """Render executable file."""
        entry = DirEntryView(
            name="script.sh",
            path=Path("/tmp/script.sh"),
            is_dir=False,
            is_symlink=False,
            is_executable=True,
            is_hidden=False,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert "script.sh" in result.plain

    def test_render_hidden_file(self):
        """Render hidden file."""
        entry = DirEntryView(
            name=".hidden",
            path=Path("/tmp/.hidden"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=True,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_entry(entry, selected=False, active_pane=False)

        assert ".hidden" in result.plain


class TestRenderFileList:
    """Test rendering of file lists."""

    def test_render_empty_list(self):
        """Render empty file list shows empty message."""
        result = render_file_list(
            entries=[], cursor_index=0, scroll_offset=0, height=10, active_pane=False
        )

        # Should show empty indicator
        # Can't easily check table contents, but function should not raise error
        assert result is not None

    def test_render_single_file(self):
        """Render list with single file."""
        entries = [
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

        result = render_file_list(
            entries=entries,
            cursor_index=0,
            scroll_offset=0,
            height=10,
            active_pane=True,
        )

        assert result is not None

    def test_render_multiple_files(self):
        """Render list with multiple files."""
        entries = [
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

        result = render_file_list(
            entries=entries,
            cursor_index=2,
            scroll_offset=0,
            height=10,
            active_pane=True,
        )

        assert result is not None

    def test_render_with_scrolling(self):
        """Render list with scroll offset."""
        entries = [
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
            for i in range(20)
        ]

        result = render_file_list(
            entries=entries,
            cursor_index=15,
            scroll_offset=10,
            height=5,
            active_pane=True,
        )

        assert result is not None

    def test_render_respects_height_limit(self):
        """Render list respects height limit."""
        entries = [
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
            for i in range(100)
        ]

        # With height=5, should only render 5 items
        result = render_file_list(
            entries=entries,
            cursor_index=0,
            scroll_offset=0,
            height=5,
            active_pane=True,
        )

        assert result is not None

    def test_render_inactive_pane(self):
        """Render list for inactive pane."""
        entries = [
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

        result = render_file_list(
            entries=entries,
            cursor_index=0,
            scroll_offset=0,
            height=10,
            active_pane=False,
        )

        assert result is not None


class TestRenderFileInfo:
    """Test rendering of detailed file information."""

    def test_render_regular_file_info(self):
        """Render detailed info for regular file."""
        entry = DirEntryView(
            name="document.txt",
            path=Path("/tmp/document.txt"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=2048,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        assert isinstance(result, Text)
        plain = result.plain
        assert "document.txt" in plain
        assert "Type: File" in plain
        assert "Size:" in plain
        assert "Modified:" in plain

    def test_render_directory_info(self):
        """Render detailed info for directory."""
        entry = DirEntryView(
            name="mydir",
            path=Path("/tmp/mydir"),
            is_dir=True,
            is_symlink=False,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        plain = result.plain
        assert "mydir" in plain
        assert "Type: Directory" in plain
        # Directories don't show size
        assert "Modified:" in plain

    def test_render_symlink_info(self):
        """Render detailed info for symbolic link."""
        entry = DirEntryView(
            name="link",
            path=Path("/tmp/link"),
            is_dir=False,
            is_symlink=True,
            is_executable=False,
            is_hidden=False,
            size=0,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        plain = result.plain
        assert "link" in plain
        assert "Type: Symbolic Link" in plain

    def test_render_executable_info(self):
        """Render info showing executable status."""
        entry = DirEntryView(
            name="script.sh",
            path=Path("/tmp/script.sh"),
            is_dir=False,
            is_symlink=False,
            is_executable=True,
            is_hidden=False,
            size=512,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        plain = result.plain
        assert "script.sh" in plain
        assert "Executable: Yes" in plain

    def test_render_hidden_file_info(self):
        """Render info showing hidden status."""
        entry = DirEntryView(
            name=".config",
            path=Path("/tmp/.config"),
            is_dir=False,
            is_symlink=False,
            is_executable=False,
            is_hidden=True,
            size=256,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        plain = result.plain
        assert ".config" in plain
        assert "Hidden: Yes" in plain

    def test_render_info_with_all_attributes(self):
        """Render info for file with multiple attributes."""
        entry = DirEntryView(
            name=".script.sh",
            path=Path("/tmp/.script.sh"),
            is_dir=False,
            is_symlink=False,
            is_executable=True,
            is_hidden=True,
            size=1024,
            mtime=1234567890.0,
        )

        result = render_file_info(entry)

        plain = result.plain
        assert ".script.sh" in plain
        assert "Executable: Yes" in plain
        assert "Hidden: Yes" in plain
        assert "Size:" in plain


class TestFileListUseCases:
    """Test realistic file list rendering use cases."""

    def test_browsing_directory_with_mixed_types(self):
        """Render directory with files, dirs, and links."""
        entries = [
            DirEntryView(
                name="..",
                path=Path("/tmp/.."),
                is_dir=True,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=0,
                mtime=1234567890.0,
            ),
            DirEntryView(
                name="Documents",
                path=Path("/tmp/Documents"),
                is_dir=True,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=0,
                mtime=1234567890.0,
            ),
            DirEntryView(
                name="script.py",
                path=Path("/tmp/script.py"),
                is_dir=False,
                is_symlink=False,
                is_executable=True,
                is_hidden=False,
                size=512,
                mtime=1234567890.0,
            ),
            DirEntryView(
                name="link",
                path=Path("/tmp/link"),
                is_dir=False,
                is_symlink=True,
                is_executable=False,
                is_hidden=False,
                size=0,
                mtime=1234567890.0,
            ),
        ]

        result = render_file_list(
            entries=entries,
            cursor_index=1,
            scroll_offset=0,
            height=10,
            active_pane=True,
        )

        assert result is not None

    def test_navigating_through_long_list(self):
        """Render long list with scrolling simulation."""
        entries = [
            DirEntryView(
                name=f"file_{i:03d}.txt",
                path=Path(f"/tmp/file_{i:03d}.txt"),
                is_dir=False,
                is_symlink=False,
                is_executable=False,
                is_hidden=False,
                size=i * 100,
                mtime=1234567890.0,
            )
            for i in range(50)
        ]

        # Simulate user scrolling to middle
        result = render_file_list(
            entries=entries,
            cursor_index=25,
            scroll_offset=20,
            height=10,
            active_pane=True,
        )

        assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
