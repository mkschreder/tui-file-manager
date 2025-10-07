"""Directory navigation and file listing."""

import asyncio
import os
from pathlib import Path

from file_manager import DirEntryView
from file_manager.utils.helpers import is_hidden, safe_resolve


class Navigator:
    """Handles directory navigation and listing."""

    @staticmethod
    async def list_directory(
        path: Path, show_hidden: bool = True
    ) -> list[DirEntryView]:
        """
        List directory contents asynchronously.

        Args:
            path: Directory path to list
            show_hidden: Whether to include hidden files

        Returns:
            List of directory entries
        """

        def _list_dir() -> list[DirEntryView]:
            """Synchronous directory listing."""
            try:
                entries: list[DirEntryView] = []

                # Always add parent directory entry first (unless at root)
                parent = path.parent
                if parent != path:
                    entries.append(
                        DirEntryView(
                            name="..",
                            path=parent,
                            is_dir=True,
                            is_symlink=False,
                            is_hidden=False,
                        )
                    )

                # List all entries
                with os.scandir(path) as it:
                    for entry in it:
                        try:
                            entry_path = Path(entry.path)
                            stat = entry.stat(follow_symlinks=False)

                            # Check if hidden
                            hidden = is_hidden(entry_path)
                            if not show_hidden and hidden:
                                continue

                            # Check if symlink
                            is_link = entry.is_symlink()

                            # Check if directory
                            is_directory = entry.is_dir(follow_symlinks=False)

                            # Check if executable (files only)
                            executable = False
                            if not is_directory:
                                try:
                                    executable = (
                                        os.access(entry.path, os.X_OK)
                                        and not is_directory
                                    )
                                except OSError:
                                    pass

                            entries.append(
                                DirEntryView(
                                    name=entry.name,
                                    path=entry_path,
                                    is_dir=is_directory,
                                    is_symlink=is_link,
                                    is_executable=executable,
                                    is_hidden=hidden,
                                    size=stat.st_size if not is_directory else 0,
                                    mtime=stat.st_mtime,
                                )
                            )
                        except (OSError, PermissionError):
                            # Skip entries we can't access
                            continue

                # Sort: directories first, then files, alphabetically
                entries.sort(
                    key=lambda e: (
                        e.name != "..",  # .. always first
                        not e.is_dir,  # Directories before files
                        e.name.lower(),  # Alphabetical
                    )
                )

                return entries

            except (PermissionError, OSError):
                # Return empty list on error
                return []

        # Run in thread to avoid blocking event loop
        return await asyncio.to_thread(_list_dir)

    @staticmethod
    async def change_directory(
        current: Path, target_name: str
    ) -> tuple[Path | None, str | None]:
        """
        Change to a new directory.

        Args:
            current: Current directory path
            target_name: Name of target directory or path

        Returns:
            Tuple of (new_path, error_message)
        """

        def _change_dir() -> tuple[Path | None, str | None]:
            """Synchronous directory change."""
            try:
                # Handle special cases
                if target_name == "..":
                    new_path = current.parent
                elif target_name == ".":
                    new_path = current
                elif target_name == "~":
                    new_path = Path.home()
                else:
                    # Resolve relative to current directory
                    new_path = current / target_name

                # Resolve and validate
                new_path = safe_resolve(new_path)

                # Check if it exists and is a directory
                if not new_path.exists():
                    return None, f"Path does not exist: {new_path}"

                if not new_path.is_dir():
                    return None, f"Not a directory: {new_path}"

                # Check if we can read it
                if not os.access(new_path, os.R_OK):
                    return None, f"Permission denied: {new_path}"

                return new_path, None

            except (PermissionError, OSError) as e:
                return None, str(e)

        return await asyncio.to_thread(_change_dir)

    @staticmethod
    async def get_parent_directory(path: Path) -> Path | None:
        """
        Get parent directory safely.

        Args:
            path: Current path

        Returns:
            Parent path or None if at root
        """

        def _get_parent() -> Path | None:
            """Synchronous parent lookup."""
            try:
                parent = path.parent
                if parent == path:
                    # At root
                    return None
                return parent
            except (OSError, RuntimeError):
                return None

        return await asyncio.to_thread(_get_parent)

    @staticmethod
    async def resolve_path(path: Path) -> Path:
        """
        Resolve path asynchronously.

        Args:
            path: Path to resolve

        Returns:
            Resolved path
        """

        def _resolve() -> Path:
            """Synchronous resolve."""
            return safe_resolve(path)

        return await asyncio.to_thread(_resolve)
