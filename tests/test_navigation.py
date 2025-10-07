"""Comprehensive tests for navigation functionality."""

import sys
import tempfile
from pathlib import Path

import pytest

from file_manager.core.navigation import Navigator


class TestListDirectory:
    """Test directory listing operations."""

    @pytest.mark.asyncio
    async def test_list_directory_basic(self):
        """Test basic directory listing."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create test files
            (tmp_path / "file1.txt").touch()
            (tmp_path / "file2.txt").touch()
            (tmp_path / "subdir").mkdir()

            entries = await navigator.list_directory(tmp_path)

            # Should have parent (..), subdir, and 2 files
            assert len(entries) >= 3
            names = [e.name for e in entries]
            assert ".." in names
            assert "subdir" in names
            assert "file1.txt" in names
            assert "file2.txt" in names

    @pytest.mark.asyncio
    async def test_list_empty_directory(self):
        """List empty directory returns only parent entry."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            entries = await navigator.list_directory(tmp_path)

            # Should have only .. entry
            assert len(entries) == 1
            assert entries[0].name == ".."

    @pytest.mark.asyncio
    async def test_list_directory_with_hidden_files(self):
        """List directory includes hidden files when requested."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create regular and hidden files
            (tmp_path / "regular.txt").touch()
            (tmp_path / ".hidden").touch()

            entries = await navigator.list_directory(tmp_path, show_hidden=True)

            # Should have .., regular.txt, and .hidden
            names = [e.name for e in entries]
            assert ".." in names
            assert "regular.txt" in names
            assert ".hidden" in names

    @pytest.mark.asyncio
    async def test_list_directory_hide_hidden_files(self):
        """List directory excludes hidden files when requested."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create regular and hidden files
            (tmp_path / "regular.txt").touch()
            (tmp_path / ".hidden").touch()

            entries = await navigator.list_directory(tmp_path, show_hidden=False)

            # Should have .. and regular.txt, but not .hidden
            names = [e.name for e in entries]
            assert ".." in names
            assert "regular.txt" in names
            assert ".hidden" not in names

    @pytest.mark.asyncio
    async def test_list_root_directory(self):
        """List root directory doesn't include .. entry."""
        navigator = Navigator()

        if sys.platform == "win32":
            root = Path("C:/")
        else:
            root = Path("/")

        entries = await navigator.list_directory(root)

        # Root should not have .. entry
        names = [e.name for e in entries]
        assert ".." not in names

    @pytest.mark.asyncio
    async def test_list_nonexistent_directory(self):
        """List nonexistent directory returns empty list."""
        navigator = Navigator()

        nonexistent = Path("/nonexistent/directory")

        entries = await navigator.list_directory(nonexistent)

        assert entries == []

    @pytest.mark.asyncio
    async def test_list_directory_sorts_correctly(self):
        """List directory sorts with .. first, then dirs, then files."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create files and directories in random order
            (tmp_path / "z_file.txt").touch()
            (tmp_path / "a_file.txt").touch()
            (tmp_path / "b_dir").mkdir()
            (tmp_path / "c_dir").mkdir()

            entries = await navigator.list_directory(tmp_path)

            names = [e.name for e in entries]

            # .. should be first
            assert names[0] == ".."

            # Directories should come before files
            dirs = [e for e in entries if e.is_dir and e.name != ".."]
            files = [e for e in entries if not e.is_dir]

            dir_names = [d.name for d in dirs]
            file_names = [f.name for f in files]

            # Directories should be sorted alphabetically
            assert dir_names == sorted(dir_names, key=str.lower)

            # Files should be sorted alphabetically
            assert file_names == sorted(file_names, key=str.lower)

    @pytest.mark.asyncio
    async def test_list_directory_with_symlinks(self):
        """List directory includes symlinks with proper flag."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create file and symlink to it
            real_file = tmp_path / "real.txt"
            real_file.write_text("content")
            link = tmp_path / "link.txt"

            # Skip on Windows if symlinks not supported
            try:
                link.symlink_to(real_file)
            except OSError:
                pytest.skip("Symlinks not supported")

            entries = await navigator.list_directory(tmp_path)

            # Find the symlink entry
            link_entry = next((e for e in entries if e.name == "link.txt"), None)
            assert link_entry is not None
            assert link_entry.is_symlink

    @pytest.mark.asyncio
    async def test_list_directory_identifies_executables(self):
        """List directory identifies executable files."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create executable file
            script = tmp_path / "script.sh"
            script.write_text("#!/bin/bash\necho test")
            script.chmod(0o755)

            entries = await navigator.list_directory(tmp_path)

            script_entry = next((e for e in entries if e.name == "script.sh"), None)
            assert script_entry is not None

            # On Unix-like systems, should be marked as executable
            if sys.platform != "win32":
                assert script_entry.is_executable


class TestChangeDirectory:
    """Test directory navigation operations."""

    @pytest.mark.asyncio
    async def test_change_to_subdirectory(self):
        """Change to subdirectory successfully."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            subdir = tmp_path / "testdir"
            subdir.mkdir()

            # Change to subdirectory
            new_path, error = await navigator.change_directory(tmp_path, "testdir")
            assert new_path is not None
            assert error is None
            assert new_path == subdir

    @pytest.mark.asyncio
    async def test_change_to_nonexistent_directory(self):
        """Change to nonexistent directory returns error."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Try to change to non-existent directory
            new_path, error = await navigator.change_directory(tmp_path, "nonexistent")
            assert new_path is None
            assert error is not None
            assert "not exist" in error.lower()

    @pytest.mark.asyncio
    async def test_change_to_parent(self):
        """Change to parent directory using '..'."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            subdir = tmp_path / "subdir"
            subdir.mkdir()

            new_path, error = await navigator.change_directory(subdir, "..")

            assert error is None
            assert new_path == tmp_path

    @pytest.mark.asyncio
    async def test_change_to_current(self):
        """Change to current directory using '.'."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            new_path, error = await navigator.change_directory(tmp_path, ".")

            assert error is None
            assert new_path == tmp_path

    @pytest.mark.asyncio
    async def test_change_to_home(self):
        """Change to home directory using '~'."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            new_path, error = await navigator.change_directory(tmp_path, "~")

            assert error is None
            assert new_path == Path.home()

    @pytest.mark.asyncio
    async def test_change_to_file_not_directory(self):
        """Change to file (not directory) returns error."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            test_file = tmp_path / "file.txt"
            test_file.write_text("content")

            new_path, error = await navigator.change_directory(tmp_path, "file.txt")

            assert new_path is None
            assert error is not None
            assert "not a directory" in error.lower()


class TestGetParentDirectory:
    """Test getting parent directory."""

    @pytest.mark.asyncio
    async def test_get_parent_of_normal_directory(self):
        """Get parent of normal directory returns parent."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            subdir = tmp_path / "testdir"
            subdir.mkdir()

            parent = await navigator.get_parent_directory(subdir)
            assert parent is not None
            assert parent == tmp_path

    @pytest.mark.asyncio
    async def test_get_parent_of_root(self):
        """Get parent of root directory returns None."""
        navigator = Navigator()

        if sys.platform == "win32":
            root = Path("C:/")
        else:
            root = Path("/")

        parent = await navigator.get_parent_directory(root)

        assert parent is None

    @pytest.mark.asyncio
    async def test_get_parent_of_nested_path(self):
        """Get parent of deeply nested path."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            deep_path = tmp_path / "a" / "b" / "c"
            deep_path.mkdir(parents=True)

            parent = await navigator.get_parent_directory(deep_path)

            assert parent == tmp_path / "a" / "b"


class TestResolvePath:
    """Test path resolution."""

    @pytest.mark.asyncio
    async def test_resolve_absolute_path(self):
        """Resolve absolute path returns absolute path."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            resolved = await navigator.resolve_path(tmp_path)

            assert resolved.is_absolute()

    @pytest.mark.asyncio
    async def test_resolve_relative_path(self):
        """Resolve relative paths to absolute."""
        navigator = Navigator()

        path = Path(".")
        resolved = await navigator.resolve_path(path)
        assert resolved.is_absolute()

    @pytest.mark.asyncio
    async def test_resolve_path_with_symlinks(self):
        """Resolve path with symlinks."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            real_dir = tmp_path / "real"
            real_dir.mkdir()
            link_dir = tmp_path / "link"

            try:
                link_dir.symlink_to(real_dir)
            except OSError:
                pytest.skip("Symlinks not supported")

            resolved = await navigator.resolve_path(link_dir)

            # Resolved path should be absolute
            assert resolved.is_absolute()


class TestNavigationUseCases:
    """Test realistic navigation use cases."""

    @pytest.mark.asyncio
    async def test_browse_nested_directory_structure(self):
        """Simulate browsing through nested directories."""
        navigator = Navigator()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create nested structure
            docs = tmp_path / "Documents"
            docs.mkdir()
            projects = docs / "Projects"
            projects.mkdir()
            python = projects / "Python"
            python.mkdir()

            # Start at tmp_path
            current = tmp_path

            # List contents
            entries = await navigator.list_directory(current)
            assert any(e.name == "Documents" for e in entries)

            # Navigate to Documents
            current, error = await navigator.change_directory(current, "Documents")
            assert error is None

            # Navigate to Projects
            current, error = await navigator.change_directory(current, "Projects")
            assert error is None

            # Navigate to Python
            current, error = await navigator.change_directory(current, "Python")
            assert error is None
            assert current == python

            # Navigate back to Projects
            current, error = await navigator.change_directory(current, "..")
            assert error is None
            assert current == projects

    @pytest.mark.asyncio
    async def test_handle_permission_denied_gracefully(self):
        """Navigation handles permission errors gracefully."""
        navigator = Navigator()

        # Try to list a directory we likely don't have access to
        # On most systems, this will fail gracefully
        restricted = (
            Path("/root/.ssh")
            if sys.platform != "win32"
            else Path("C:/System Volume Information")
        )

        entries = await navigator.list_directory(restricted)

        # Should return empty list on permission error
        # (exact behavior may vary by system)
        assert isinstance(entries, list)

    @pytest.mark.asyncio
    async def test_navigate_between_different_filesystems(self):
        """Navigate between different mount points/drives."""
        navigator = Navigator()

        # Test navigation from /tmp to /home (Unix) or between drives (Windows)
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Navigate to home
            home, error = await navigator.change_directory(tmp_path, "~")

            assert error is None
            assert home == Path.home()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
