"""Helper functions for formatting and utilities."""

import sys
from datetime import datetime
from pathlib import Path


def format_size(size: int) -> str:
    """Format byte size as human-readable string."""
    if size < 0:
        return "N/A"

    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    unit_index = 0
    size_float = float(size)

    while size_float >= 1024.0 and unit_index < len(units) - 1:
        size_float /= 1024.0
        unit_index += 1

    if unit_index == 0:
        return f"{int(size_float)} {units[unit_index]}"
    return f"{size_float:.1f} {units[unit_index]}"


def format_time(timestamp: float) -> str:
    """Format timestamp as human-readable string."""
    try:
        dt = datetime.fromtimestamp(timestamp)
        now = datetime.now()

        # If same year, omit year
        if dt.year == now.year:
            return dt.strftime("%b %d %H:%M")
        return dt.strftime("%b %d  %Y")
    except (ValueError, OSError):
        return "Invalid date"


def format_path_short(path: Path | str, max_length: int = 50) -> str:
    """Format path with ellipsis if too long."""
    path_str = str(path) if path else ""
    if not path_str:
        return ""

    if len(path_str) <= max_length:
        return path_str

    # Try to show start and end
    if max_length > 10:
        left_chars = (max_length - 3) // 2
        right_chars = max_length - 3 - left_chars
        return f"{path_str[:left_chars]}...{path_str[-right_chars:]}"

    return "..." + path_str[-(max_length - 3) :]


def is_hidden(path: Path) -> bool:
    """Check if path is hidden.

    On Unix: starts with dot. On Windows: has hidden attribute.
    """
    # Check Unix-style hidden files
    if path.name.startswith(".") and path.name not in (".", ".."):
        return True

    # Check Windows hidden attribute
    if sys.platform == "win32":
        try:
            import ctypes

            attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
            if attrs != -1:
                FILE_ATTRIBUTE_HIDDEN = 0x2
                return bool(attrs & FILE_ATTRIBUTE_HIDDEN)
        except (AttributeError, OSError):
            pass

    return False


def safe_resolve(path: Path) -> Path:
    """Safely resolve a path, returning the original on error."""
    try:
        return path.resolve()
    except (OSError, RuntimeError):
        return path


def get_parent_safely(path: Path) -> Path | None:
    """Get parent directory, handling root gracefully."""
    try:
        parent = path.parent
        if parent == path:
            # At root
            return None
        return parent
    except (OSError, RuntimeError):
        return None


def format_error(error: Exception, context: str | None = None) -> str:
    """Format an exception as a user-friendly error message."""
    error_type = type(error).__name__
    error_msg = str(error)

    if context:
        return f"{context}: {error_type}: {error_msg}"
    return f"{error_type}: {error_msg}"


def truncate_middle(text: str, max_length: int) -> str:
    """Truncate text in the middle with ellipsis."""
    if len(text) <= max_length:
        return text

    if max_length < 3:
        return "..."

    left_chars = (max_length - 3) // 2
    right_chars = max_length - 3 - left_chars
    return f"{text[:left_chars]}...{text[-right_chars:]}"


def get_file_icon(entry_name: str, is_dir: bool) -> str:
    """Get a simple icon/prefix for a file or directory."""
    if is_dir:
        return "📁"
    # Simple extension-based icons
    ext = Path(entry_name).suffix.lower()
    if ext in (".py", ".pyx", ".pyi"):
        return "🐍"
    elif ext in (".js", ".jsx", ".ts", ".tsx"):
        return "📜"
    elif ext in (".md", ".txt", ".rst"):
        return "📄"
    elif ext in (".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp"):
        return "🖼️"
    elif ext in (".mp4", ".mov", ".avi", ".mkv"):
        return "🎬"
    elif ext in (".mp3", ".wav", ".flac", ".ogg"):
        return "🎵"
    elif ext in (".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar"):
        return "📦"
    elif ext in (".pdf",):
        return "📕"
    elif ext in (".json", ".yaml", ".yml", ".toml", ".xml"):
        return "⚙️"
    else:
        return "📄"
