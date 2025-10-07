"""Tests for helper utility functions."""

import sys
from datetime import datetime
from pathlib import Path

import pytest

from file_manager.utils.helpers import (
    format_error,
    format_path_short,
    format_size,
    format_time,
    get_file_icon,
    get_parent_safely,
    is_hidden,
    safe_resolve,
    truncate_middle,
)


class TestFormatSize:
    """Test byte size formatting."""

    def test_format_bytes(self):
        """Format sizes less than 1KB as bytes."""
        assert format_size(0) == "0 B"
        assert format_size(100) == "100 B"
        assert format_size(1023) == "1023 B"

    def test_format_kilobytes(self):
        """Format sizes in KB range."""
        assert format_size(1024) == "1.0 KB"
        assert format_size(2048) == "2.0 KB"
        assert format_size(1536) == "1.5 KB"

    def test_format_megabytes(self):
        """Format sizes in MB range."""
        assert format_size(1024 * 1024) == "1.0 MB"
        assert format_size(5 * 1024 * 1024) == "5.0 MB"
        assert format_size(1536 * 1024) == "1.5 MB"

    def test_format_gigabytes(self):
        """Format sizes in GB range."""
        assert format_size(1024 * 1024 * 1024) == "1.0 GB"
        assert format_size(2 * 1024 * 1024 * 1024) == "2.0 GB"

    def test_format_terabytes(self):
        """Format sizes in TB range."""
        assert format_size(1024 * 1024 * 1024 * 1024) == "1.0 TB"
        assert format_size(2 * 1024 * 1024 * 1024 * 1024) == "2.0 TB"

    def test_format_petabytes(self):
        """Format sizes in PB range."""
        size_pb = 1024 * 1024 * 1024 * 1024 * 1024
        assert format_size(size_pb) == "1.0 PB"

    def test_format_negative_size(self):
        """Format negative sizes as N/A."""
        assert format_size(-1) == "N/A"
        assert format_size(-1000) == "N/A"

    def test_format_large_values(self):
        """Format very large byte values."""
        # Should stop at PB
        very_large = 2048 * 1024 * 1024 * 1024 * 1024
        result = format_size(very_large)
        assert "PB" in result


class TestFormatTime:
    """Test timestamp formatting."""

    def test_format_recent_time_same_year(self):
        """Format recent timestamps without year."""
        # Create timestamp for today
        now = datetime.now()
        timestamp = now.timestamp()

        result = format_time(timestamp)

        # Should not include year
        assert str(now.year) not in result
        assert now.strftime("%b") in result

    def test_format_old_time_different_year(self):
        """Format old timestamps with year."""
        # Create timestamp for 2 years ago
        old_date = datetime(2020, 5, 15, 10, 30)
        timestamp = old_date.timestamp()

        result = format_time(timestamp)

        # Should include year
        assert "2020" in result
        assert "May" in result

    def test_format_invalid_timestamp(self):
        """Format invalid timestamps gracefully."""
        result = format_time(-1)
        # -1 is actually a valid timestamp (1 second before epoch)
        assert isinstance(result, str)

    def test_format_zero_timestamp(self):
        """Format zero timestamp (epoch start)."""
        result = format_time(0)
        # Should not raise error
        assert isinstance(result, str)
        assert result != "Invalid date"

    def test_format_far_future_timestamp(self):
        """Format far future timestamps."""
        # Year 3000
        future = datetime(3000, 1, 1).timestamp()
        result = format_time(future)
        assert "3000" in result


class TestFormatPathShort:
    """Test path shortening."""

    def test_short_path_unchanged(self):
        """Short paths are returned unchanged."""
        path = "/home/user"
        result = format_path_short(path, max_length=50)
        assert result == path

    def test_empty_path(self):
        """Empty paths return empty string."""
        assert format_path_short("", max_length=50) == ""
        # Path("") becomes "." which is not empty
        assert format_path_short(Path(""), max_length=50) == "."

    def test_long_path_truncated(self):
        """Long paths are truncated with ellipsis."""
        long_path = "/home/user/documents/projects/python/myproject/src/module/file.py"
        result = format_path_short(long_path, max_length=30)

        assert len(result) == 30
        assert "..." in result
        assert result.startswith("/home/user")
        assert result.endswith("file.py")

    def test_path_exactly_max_length(self):
        """Paths exactly at max length are unchanged."""
        path = "/home/user/docs"  # 15 chars
        result = format_path_short(path, max_length=15)
        assert result == path

    def test_very_short_max_length(self):
        """Handle very short max_length values."""
        path = "/home/user/documents"
        result = format_path_short(path, max_length=10)

        assert len(result) == 10
        assert "..." in result

    def test_path_object_input(self):
        """Accept Path objects as input."""
        path = Path("/home/user/documents")
        result = format_path_short(path, max_length=10)
        assert isinstance(result, str)
        assert len(result) == 10


class TestIsHidden:
    """Test hidden file detection."""

    def test_regular_file_not_hidden(self):
        """Regular files are not hidden."""
        path = Path("/tmp/regular_file.txt")
        assert not is_hidden(path)

    def test_dotfile_is_hidden(self):
        """Files starting with dot are hidden."""
        path = Path("/tmp/.hidden_file")
        assert is_hidden(path)

    def test_dot_and_dotdot_not_hidden(self):
        """'.' and '..' are not considered hidden."""
        assert not is_hidden(Path("."))
        assert not is_hidden(Path(".."))

    def test_hidden_directory(self):
        """Hidden directories starting with dot."""
        path = Path("/home/user/.config")
        assert is_hidden(path)

    def test_nested_hidden_file(self):
        """Files in hidden directories."""
        path = Path("/home/user/.cache/file.txt")
        # Only the immediate name matters, not parent
        assert not is_hidden(path)

        # But .cache itself is hidden
        assert is_hidden(Path("/home/user/.cache"))


class TestSafeResolve:
    """Test safe path resolution."""

    def test_resolve_valid_path(self):
        """Resolve valid absolute path."""
        path = Path.cwd()
        result = safe_resolve(path)
        assert result.is_absolute()

    def test_resolve_returns_path_on_error(self):
        """Return original path if resolution fails."""
        # Create a path that might cause issues
        path = Path("/tmp/test_path")
        result = safe_resolve(path)
        # Should return a Path object
        assert isinstance(result, Path)

    def test_resolve_relative_path(self):
        """Resolve relative paths."""
        path = Path(".")
        result = safe_resolve(path)
        assert result.is_absolute()


class TestGetParentSafely:
    """Test safe parent directory retrieval."""

    def test_get_parent_of_normal_path(self):
        """Get parent of normal path."""
        path = Path("/home/user/documents")
        parent = get_parent_safely(path)
        assert parent == Path("/home/user")

    def test_get_parent_of_root(self):
        """Get parent of root returns None."""
        if sys.platform == "win32":
            root = Path("C:/")
        else:
            root = Path("/")

        parent = get_parent_safely(root)
        assert parent is None

    def test_get_parent_of_relative_path(self):
        """Get parent of relative path."""
        path = Path("documents/file.txt")
        parent = get_parent_safely(path)
        assert parent == Path("documents")


class TestFormatError:
    """Test error message formatting."""

    def test_format_exception_without_context(self):
        """Format exception without additional context."""
        error = ValueError("Invalid input")
        result = format_error(error)

        assert "ValueError" in result
        assert "Invalid input" in result

    def test_format_exception_with_context(self):
        """Format exception with context."""
        error = FileNotFoundError("File not found")
        result = format_error(error, context="Opening file")

        assert "Opening file" in result
        assert "FileNotFoundError" in result
        assert "File not found" in result

    def test_format_different_exception_types(self):
        """Format various exception types."""
        exceptions = [
            ValueError("test"),
            OSError("test"),
            RuntimeError("test"),
            TypeError("test"),
        ]

        for exc in exceptions:
            result = format_error(exc)
            assert type(exc).__name__ in result
            assert "test" in result


class TestTruncateMiddle:
    """Test middle truncation."""

    def test_short_text_unchanged(self):
        """Short text is not truncated."""
        text = "short"
        result = truncate_middle(text, 20)
        assert result == text

    def test_long_text_truncated(self):
        """Long text is truncated in the middle."""
        text = "This is a very long text that needs truncation"
        result = truncate_middle(text, 20)

        assert len(result) == 20
        assert "..." in result
        assert result.startswith("This is")
        assert result.endswith("ncation")

    def test_text_exactly_max_length(self):
        """Text exactly at max length is unchanged."""
        text = "exactly_20_chars_now"
        result = truncate_middle(text, 20)
        assert result == text

    def test_very_short_max_length(self):
        """Handle very short max lengths."""
        text = "Long text here"
        result = truncate_middle(text, 2)
        # When max_length < 3, returns just "..."
        assert result == "..."

    def test_empty_text(self):
        """Empty text returns empty."""
        assert truncate_middle("", 10) == ""


class TestGetFileIcon:
    """Test file icon/prefix retrieval."""

    def test_directory_icon(self):
        """Directories get folder icon."""
        icon = get_file_icon("mydir", is_dir=True)
        assert icon == "📁"

    def test_python_file_icon(self):
        """Python files get python icon."""
        for ext in [".py", ".pyx", ".pyi"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "🐍"

    def test_javascript_file_icon(self):
        """JavaScript/TypeScript files get script icon."""
        for ext in [".js", ".jsx", ".ts", ".tsx"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "📜"

    def test_markdown_file_icon(self):
        """Markdown/text files get document icon."""
        for ext in [".md", ".txt", ".rst"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "📄"

    def test_image_file_icon(self):
        """Image files get image icon."""
        for ext in [".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "🖼️"

    def test_video_file_icon(self):
        """Video files get video icon."""
        for ext in [".mp4", ".mov", ".avi", ".mkv"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "🎬"

    def test_audio_file_icon(self):
        """Audio files get audio icon."""
        for ext in [".mp3", ".wav", ".flac", ".ogg"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "🎵"

    def test_archive_file_icon(self):
        """Archive files get package icon."""
        for ext in [".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar"]:
            icon = get_file_icon(f"file{ext}", is_dir=False)
            assert icon == "📦"

    def test_pdf_file_icon(self):
        """PDF files get book icon."""
        icon = get_file_icon("document.pdf", is_dir=False)
        assert icon == "📕"

    def test_config_file_icon(self):
        """Config files get settings icon."""
        for ext in [".json", ".yaml", ".yml", ".toml", ".xml"]:
            icon = get_file_icon(f"config{ext}", is_dir=False)
            assert icon == "⚙️"

    def test_unknown_file_icon(self):
        """Unknown files get generic document icon."""
        icon = get_file_icon("file.unknown", is_dir=False)
        assert icon == "📄"

    def test_case_insensitive_extension(self):
        """File extension matching is case-insensitive."""
        icon = get_file_icon("FILE.PY", is_dir=False)
        assert icon == "🐍"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
