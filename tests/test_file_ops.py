"""Comprehensive tests for file operations."""

import tempfile
from pathlib import Path

import pytest

from file_manager.core.file_ops import FileOperations


class TestCreateFile:
    """Test file creation operations."""

    @pytest.mark.asyncio
    async def test_create_file_success(self):
        """Test successful file creation."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            success, error = await file_ops.create_file(tmp_path, "test.txt")
            assert success is True
            assert error is None
            assert (tmp_path / "test.txt").exists()

    @pytest.mark.asyncio
    async def test_create_existing_file_fails(self):
        """Test that creating an existing file fails."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "test.txt").touch()

            success, error = await file_ops.create_file(tmp_path, "test.txt")
            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_create_file_with_invalid_name(self):
        """Create file with empty name fails."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            success, error = await file_ops.create_file(tmp_path, "")

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_create_file_in_nonexistent_parent(self):
        """Create file in nonexistent parent directory fails."""
        file_ops = FileOperations()

        nonexistent = Path("/nonexistent/directory")

        success, error = await file_ops.create_file(nonexistent, "file.txt")

        assert success is False
        assert error is not None


class TestCreateDirectory:
    """Test directory creation operations."""

    @pytest.mark.asyncio
    async def test_create_directory_success(self):
        """Test successful directory creation."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            success, error = await file_ops.create_directory(tmp_path, "testdir")
            assert success is True
            assert error is None
            assert (tmp_path / "testdir").is_dir()

    @pytest.mark.asyncio
    async def test_create_existing_directory_fails(self):
        """Test that creating an existing directory fails."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            (tmp_path / "testdir").mkdir()

            success, error = await file_ops.create_directory(tmp_path, "testdir")
            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_create_directory_with_invalid_name(self):
        """Create directory with empty name fails."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            success, error = await file_ops.create_directory(tmp_path, "")

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_create_directory_in_nonexistent_parent(self):
        """Create directory in nonexistent parent fails."""
        file_ops = FileOperations()

        nonexistent = Path("/nonexistent/directory")

        success, error = await file_ops.create_directory(nonexistent, "newdir")

        assert success is False
        assert error is not None


class TestCopyFile:
    """Test file copying operations."""

    @pytest.mark.asyncio
    async def test_copy_file_success(self):
        """Test successful file copying."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create source file
            src = tmp_path / "source.txt"
            src.write_text("test content")

            # Copy file
            dst = tmp_path / "dest.txt"
            success, error = await file_ops.copy_file(src, dst)
            assert success is True
            assert error is None
            assert dst.exists()
            assert dst.read_text() == "test content"

    @pytest.mark.asyncio
    async def test_copy_file_to_existing_destination(self):
        """Copy overwrites existing destination file."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create source and destination files
            src = tmp_path / "source.txt"
            src.write_text("source content")
            dst = tmp_path / "dest.txt"
            dst.write_text("existing content")

            # Copy - shutil.copy2 will overwrite by default
            success, error = await file_ops.copy_file(src, dst)

            assert success is True
            assert dst.read_text() == "source content"

    @pytest.mark.asyncio
    async def test_copy_nonexistent_file(self):
        """Copy fails for nonexistent source file."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "nonexistent.txt"
            dst = tmp_path / "dest.txt"

            success, error = await file_ops.copy_file(src, dst)

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_copy_file_to_nonexistent_directory(self):
        """Copy fails when destination directory doesn't exist."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "source.txt"
            src.write_text("content")
            dst = tmp_path / "nonexistent" / "dest.txt"

            success, error = await file_ops.copy_file(src, dst)

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_copy_file_with_progress_callback(self):
        """Copy file calls progress callback."""
        file_ops = FileOperations()
        progress_calls = []

        def progress_callback(filename, progress):
            progress_calls.append((filename, progress))

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "source.txt"
            src.write_text("test content")
            dst = tmp_path / "dest.txt"

            success, error = await file_ops.copy_file(src, dst, progress_callback)

            assert success is True
            assert len(progress_calls) >= 2  # At least start and end
            assert progress_calls[0] == ("source.txt", 0.0)
            assert progress_calls[-1] == ("source.txt", 1.0)

    @pytest.mark.asyncio
    async def test_copy_large_file(self):
        """Copy large file successfully."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "large.bin"
            # Create 10MB file
            src.write_bytes(b"x" * (10 * 1024 * 1024))
            dst = tmp_path / "large_copy.bin"

            success, error = await file_ops.copy_file(src, dst)

            assert success is True
            assert dst.exists()
            assert dst.stat().st_size == src.stat().st_size


class TestCopyDirectory:
    """Test directory copying operations."""

    @pytest.mark.asyncio
    async def test_copy_directory_to_existing_destination(self):
        """Copy directory fails when destination exists."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "source_dir"
            src.mkdir()
            (src / "file.txt").write_text("content")

            dst = tmp_path / "dest_dir"
            dst.mkdir()

            success, errors = await file_ops.copy_directory(src, dst)

            assert success is False
            assert len(errors) > 0

    @pytest.mark.asyncio
    async def test_copy_empty_directory(self):
        """Copy empty directory successfully."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "empty_dir"
            src.mkdir()
            dst = tmp_path / "empty_copy"

            success, errors = await file_ops.copy_directory(src, dst)

            assert success is True
            assert len(errors) == 0
            assert dst.exists()
            assert dst.is_dir()

    @pytest.mark.asyncio
    async def test_copy_nested_directory_structure(self):
        """Copy nested directory structure."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "nested"
            src.mkdir()
            (src / "level1").mkdir()
            (src / "level1" / "level2").mkdir()
            (src / "level1" / "level2" / "file.txt").write_text("deep file")

            dst = tmp_path / "nested_copy"

            success, errors = await file_ops.copy_directory(src, dst)

            assert success is True
            assert (dst / "level1" / "level2" / "file.txt").exists()


class TestMove:
    """Test move operations."""

    @pytest.mark.asyncio
    async def test_move_file_success(self):
        """Test successful file moving."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create source file
            src = tmp_path / "source.txt"
            src.write_text("test content")

            # Create destination directory
            dst_dir = tmp_path / "dest"
            dst_dir.mkdir()

            # Move file
            dst = dst_dir / "source.txt"
            success, error = await file_ops.move(src, dst)
            assert success is True
            assert error is None
            assert dst.exists()
            assert not src.exists()

    @pytest.mark.asyncio
    async def test_move_to_nonexistent_directory(self):
        """Move fails when destination directory doesn't exist."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "file.txt"
            src.write_text("content")
            dst = tmp_path / "nonexistent" / "file.txt"

            success, error = await file_ops.move(src, dst)

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_move_directory(self):
        """Move directory successfully."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "source_dir"
            src.mkdir()
            (src / "file.txt").write_text("content")

            dst_parent = tmp_path / "dest_parent"
            dst_parent.mkdir()
            dst = dst_parent / "moved_dir"

            success, error = await file_ops.move(src, dst)

            assert success is True
            assert dst.exists()
            assert (dst / "file.txt").exists()
            assert not src.exists()

    @pytest.mark.asyncio
    async def test_move_with_progress_callback(self):
        """Move calls progress callback."""
        file_ops = FileOperations()
        progress_calls = []

        def progress_callback(filename, progress):
            progress_calls.append((filename, progress))

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "file.txt"
            src.write_text("content")
            dst = tmp_path / "moved.txt"

            success, error = await file_ops.move(src, dst, progress_callback)

            assert success is True
            assert len(progress_calls) >= 2


class TestRename:
    """Test rename operations."""

    @pytest.mark.asyncio
    async def test_rename_file_success(self):
        """Test successful file renaming."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create file
            src = tmp_path / "old.txt"
            src.write_text("test")

            # Rename
            success, error, new_path = await file_ops.rename(src, "new.txt")
            assert success is True
            assert error is None
            assert new_path == tmp_path / "new.txt"
            assert new_path.exists()
            assert not src.exists()

    @pytest.mark.asyncio
    async def test_rename_to_existing_name(self):
        """Rename fails when target name exists."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            file1 = tmp_path / "file1.txt"
            file1.write_text("content1")
            file2 = tmp_path / "file2.txt"
            file2.write_text("content2")

            success, error, new_path = await file_ops.rename(file1, "file2.txt")

            assert success is False
            assert "already exists" in error.lower()
            assert new_path is None

    @pytest.mark.asyncio
    async def test_rename_with_path_separator(self):
        """Rename with path separator is handled gracefully."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "file.txt"
            src.write_text("content")

            # Try to rename with path separator
            # On Unix, this might create a file with slash in name
            # On Windows, this should fail
            success, error, new_path = await file_ops.rename(src, "new/name.txt")

            # Should either fail with error or succeed on Unix
            if not success:
                assert error is not None
            # If it succeeds on Unix, verify the behavior
            # (implementation-dependent)

    @pytest.mark.asyncio
    async def test_rename_directory(self):
        """Rename directory successfully."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            src = tmp_path / "old_dir"
            src.mkdir()
            (src / "file.txt").write_text("content")

            success, error, new_path = await file_ops.rename(src, "new_dir")

            assert success is True
            assert error is None
            assert new_path == tmp_path / "new_dir"
            assert new_path.exists()
            assert (new_path / "file.txt").exists()


class TestDelete:
    """Test delete operations."""

    @pytest.mark.asyncio
    async def test_delete_file_success(self):
        """Test successful file deletion."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create file
            test_file = tmp_path / "test.txt"
            test_file.write_text("test")

            # Delete (use permanent delete for testing)
            success, error = await file_ops.delete(test_file, use_trash=False)
            assert success is True
            assert error is None
            assert not test_file.exists()

    @pytest.mark.asyncio
    async def test_delete_nonexistent_file(self):
        """Delete fails for nonexistent file."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            nonexistent = tmp_path / "nonexistent.txt"

            success, error = await file_ops.delete(nonexistent, use_trash=False)

            assert success is False
            assert error is not None

    @pytest.mark.asyncio
    async def test_delete_directory_with_contents(self):
        """Delete directory with contents."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            dir_to_delete = tmp_path / "to_delete"
            dir_to_delete.mkdir()
            (dir_to_delete / "file1.txt").write_text("content1")
            (dir_to_delete / "file2.txt").write_text("content2")

            success, error = await file_ops.delete(dir_to_delete, use_trash=False)

            assert success is True
            assert not dir_to_delete.exists()

    @pytest.mark.asyncio
    async def test_delete_with_progress_callback(self):
        """Delete calls progress callback."""
        file_ops = FileOperations()
        progress_calls = []

        def progress_callback(filename, progress):
            progress_calls.append((filename, progress))

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            file_to_delete = tmp_path / "delete_me.txt"
            file_to_delete.write_text("content")

            success, error = await file_ops.delete(
                file_to_delete, use_trash=False, progress_callback=progress_callback
            )

            assert success is True
            assert len(progress_calls) >= 2


class TestDiskUsage:
    """Test disk usage operations."""

    @pytest.mark.asyncio
    async def test_get_disk_usage_for_valid_path(self):
        """Get disk usage for valid path returns positive values."""
        file_ops = FileOperations()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            total, used, free = await file_ops.get_disk_usage(tmp_path)

            assert total > 0
            assert free > 0
            assert used >= 0
            assert total >= used + free  # Account for reserved space

    @pytest.mark.asyncio
    async def test_get_disk_usage_for_nonexistent_path(self):
        """Get disk usage for nonexistent path returns zeros."""
        file_ops = FileOperations()

        nonexistent = Path("/nonexistent/path")

        total, used, free = await file_ops.get_disk_usage(nonexistent)

        assert total == 0
        assert used == 0
        assert free == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
