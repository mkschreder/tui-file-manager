"""Shared test fixtures for file manager tests."""

from pathlib import Path

import pytest

from file_manager import DirEntryView


@pytest.fixture
def sample_dir_entry():
    """Create a sample directory entry."""
    return DirEntryView(
        name="sample.txt",
        path=Path("/tmp/sample.txt"),
        is_dir=False,
        is_symlink=False,
        is_executable=False,
        is_hidden=False,
        size=1024,
        mtime=1234567890.0,
    )


@pytest.fixture
def sample_directory_entry():
    """Create a sample directory entry."""
    return DirEntryView(
        name="sample_dir",
        path=Path("/tmp/sample_dir"),
        is_dir=True,
        is_symlink=False,
        is_executable=False,
        is_hidden=False,
        size=0,
        mtime=1234567890.0,
    )


@pytest.fixture
def parent_dir_entry():
    """Create a parent directory (..) entry."""
    return DirEntryView(
        name="..",
        path=Path("/tmp/.."),
        is_dir=True,
        is_symlink=False,
        is_executable=False,
        is_hidden=False,
        size=0,
        mtime=1234567890.0,
    )


def create_file_entry(
    name: str,
    path: Path | None = None,
    size: int = 1024,
    is_executable: bool = False,
    is_hidden: bool = False,
) -> DirEntryView:
    """Helper to create a file entry with default values.

    Args:
        name: Name of the file
        path: Path to the file (defaults to /tmp/<name>)
        size: Size of the file in bytes
        is_executable: Whether the file is executable
        is_hidden: Whether the file is hidden

    Returns:
        DirEntryView object representing a file
    """
    if path is None:
        path = Path(f"/tmp/{name}")

    return DirEntryView(
        name=name,
        path=path,
        is_dir=False,
        is_symlink=False,
        is_executable=is_executable,
        is_hidden=is_hidden,
        size=size,
        mtime=1234567890.0,
    )


def create_dir_entry(
    name: str,
    path: Path | None = None,
    is_hidden: bool = False,
) -> DirEntryView:
    """Helper to create a directory entry with default values.

    Args:
        name: Name of the directory
        path: Path to the directory (defaults to /tmp/<name>)
        is_hidden: Whether the directory is hidden

    Returns:
        DirEntryView object representing a directory
    """
    if path is None:
        path = Path(f"/tmp/{name}")

    return DirEntryView(
        name=name,
        path=path,
        is_dir=True,
        is_symlink=False,
        is_executable=False,
        is_hidden=is_hidden,
        size=0,
        mtime=1234567890.0,
    )


def create_symlink_entry(
    name: str,
    path: Path | None = None,
    is_dir: bool = False,
) -> DirEntryView:
    """Helper to create a symlink entry with default values.

    Args:
        name: Name of the symlink
        path: Path to the symlink (defaults to /tmp/<name>)
        is_dir: Whether the symlink points to a directory

    Returns:
        DirEntryView object representing a symlink
    """
    if path is None:
        path = Path(f"/tmp/{name}")

    return DirEntryView(
        name=name,
        path=path,
        is_dir=is_dir,
        is_symlink=True,
        is_executable=False,
        is_hidden=False,
        size=0,
        mtime=1234567890.0,
    )


def create_multiple_file_entries(
    count: int, prefix: str = "file"
) -> list[DirEntryView]:
    """Helper to create multiple file entries.

    Args:
        count: Number of file entries to create
        prefix: Prefix for the file names

    Returns:
        List of DirEntryView objects representing files
    """
    return [
        create_file_entry(
            name=f"{prefix}{i:02d}.txt",
            path=Path(f"/tmp/{prefix}{i:02d}.txt"),
            size=i * 100,
        )
        for i in range(count)
    ]


# Export helper functions for use in tests
__all__ = [
    "sample_dir_entry",
    "sample_directory_entry",
    "parent_dir_entry",
    "create_file_entry",
    "create_dir_entry",
    "create_symlink_entry",
    "create_multiple_file_entries",
]
