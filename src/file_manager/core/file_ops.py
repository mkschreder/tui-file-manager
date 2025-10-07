"""File operations with async support and progress tracking."""

import asyncio
import shutil
from collections.abc import Callable
from pathlib import Path

try:
    import send2trash

    HAS_SEND2TRASH = True
except ImportError:
    HAS_SEND2TRASH = False


class FileOperationError(Exception):
    """Base exception for file operation errors."""

    pass


class FileOperations:
    """Handles file system operations asynchronously."""

    @staticmethod
    async def copy_file(
        src: Path,
        dst: Path,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> tuple[bool, str | None]:
        """
        Copy a single file.

        Args:
            src: Source file path
            dst: Destination file path
            progress_callback: Optional callback(filename, progress_ratio)

        Returns:
            Tuple of (success, error_message)
        """

        def _copy() -> tuple[bool, str | None]:
            try:
                if progress_callback:
                    progress_callback(src.name, 0.0)

                shutil.copy2(src, dst)

                if progress_callback:
                    progress_callback(src.name, 1.0)

                return True, None
            except (OSError, shutil.Error) as e:
                return False, str(e)

        return await asyncio.to_thread(_copy)

    @staticmethod
    async def copy_directory(
        src: Path,
        dst: Path,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> tuple[bool, list[str]]:
        """
        Copy a directory recursively.

        Args:
            src: Source directory path
            dst: Destination directory path
            progress_callback: Optional callback(filename, progress_ratio)

        Returns:
            Tuple of (success, list_of_errors)
        """

        def _copy_dir() -> tuple[bool, list[str]]:
            errors = []
            try:
                if progress_callback:
                    progress_callback(src.name, 0.0)

                def on_error(func, path, exc_info):
                    errors.append(f"Error copying {path}: {exc_info[1]}")

                shutil.copytree(
                    src,
                    dst,
                    dirs_exist_ok=False,
                    copy_function=shutil.copy2,
                    symlinks=True,
                    ignore_dangling_symlinks=True,
                )

                if progress_callback:
                    progress_callback(src.name, 1.0)

                return len(errors) == 0, errors
            except (OSError, shutil.Error) as e:
                errors.append(str(e))
                return False, errors

        return await asyncio.to_thread(_copy_dir)

    @staticmethod
    async def move(
        src: Path,
        dst: Path,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> tuple[bool, str | None]:
        """
        Move a file or directory.

        Args:
            src: Source path
            dst: Destination path
            progress_callback: Optional callback(filename, progress_ratio)

        Returns:
            Tuple of (success, error_message)
        """

        def _move() -> tuple[bool, str | None]:
            try:
                if progress_callback:
                    progress_callback(src.name, 0.0)

                shutil.move(str(src), str(dst))

                if progress_callback:
                    progress_callback(src.name, 1.0)

                return True, None
            except (OSError, shutil.Error) as e:
                return False, str(e)

        return await asyncio.to_thread(_move)

    @staticmethod
    async def delete(
        path: Path,
        use_trash: bool = True,
        progress_callback: Callable[[str, float], None] | None = None,
    ) -> tuple[bool, str | None]:
        """
        Delete a file or directory.

        Args:
            path: Path to delete
            use_trash: If True, move to trash (if available)
            progress_callback: Optional callback(filename, progress_ratio)

        Returns:
            Tuple of (success, error_message)
        """

        def _delete() -> tuple[bool, str | None]:
            try:
                if progress_callback:
                    progress_callback(path.name, 0.0)

                if use_trash and HAS_SEND2TRASH:
                    send2trash.send2trash(str(path))
                else:
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink()

                if progress_callback:
                    progress_callback(path.name, 1.0)

                return True, None
            except (OSError, shutil.Error) as e:
                return False, str(e)

        return await asyncio.to_thread(_delete)

    @staticmethod
    async def rename(src: Path, new_name: str) -> tuple[bool, str | None, Path | None]:
        """
        Rename a file or directory.

        Args:
            src: Source path
            new_name: New name (not full path)

        Returns:
            Tuple of (success, error_message, new_path)
        """

        def _rename() -> tuple[bool, str | None, Path | None]:
            try:
                # Construct new path in same directory
                new_path = src.parent / new_name

                # Check if target already exists
                if new_path.exists():
                    return False, f"File already exists: {new_name}", None

                src.rename(new_path)
                return True, None, new_path
            except (OSError, ValueError) as e:
                return False, str(e), None

        return await asyncio.to_thread(_rename)

    @staticmethod
    async def create_directory(path: Path, name: str) -> tuple[bool, str | None]:
        """
        Create a new directory.

        Args:
            path: Parent directory path
            name: New directory name

        Returns:
            Tuple of (success, error_message)
        """

        def _mkdir() -> tuple[bool, str | None]:
            try:
                new_dir = path / name
                if new_dir.exists():
                    return False, f"Directory already exists: {name}"

                new_dir.mkdir(parents=False, exist_ok=False)
                return True, None
            except (OSError, ValueError) as e:
                return False, str(e)

        return await asyncio.to_thread(_mkdir)

    @staticmethod
    async def create_file(path: Path, name: str) -> tuple[bool, str | None]:
        """
        Create a new empty file.

        Args:
            path: Parent directory path
            name: New file name

        Returns:
            Tuple of (success, error_message)
        """

        def _touch() -> tuple[bool, str | None]:
            try:
                new_file = path / name
                if new_file.exists():
                    return False, f"File already exists: {name}"

                new_file.touch(exist_ok=False)
                return True, None
            except (OSError, ValueError) as e:
                return False, str(e)

        return await asyncio.to_thread(_touch)

    @staticmethod
    async def get_disk_usage(path: Path) -> tuple[int, int, int]:
        """
        Get disk usage for a path.

        Args:
            path: Path to check

        Returns:
            Tuple of (total, used, free) in bytes
        """

        def _usage() -> tuple[int, int, int]:
            try:
                usage = shutil.disk_usage(path)
                return usage.total, usage.used, usage.free
            except (OSError, ValueError):
                return 0, 0, 0

        return await asyncio.to_thread(_usage)
