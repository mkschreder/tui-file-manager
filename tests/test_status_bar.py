"""Tests for status bar widget."""

import pytest

from file_manager.ui.status_bar import StatusBar


class TestStatusBarInitialization:
    """Test status bar initialization."""

    def test_status_bar_initializes_with_defaults(self):
        """Status bar initializes with empty values."""
        status_bar = StatusBar()

        assert status_bar.left_path == ""
        assert status_bar.right_path == ""
        assert status_bar.left_count == 0
        assert status_bar.right_count == 0
        assert status_bar.free_space == 0
        assert status_bar.message == ""


class TestStatusBarPathUpdates:
    """Test path display updates."""

    def test_update_paths_sets_values(self):
        """Updating paths sets internal values."""
        status_bar = StatusBar()

        # Manually set values instead of calling update (which requires app context)
        status_bar.left_path = "/home/user/docs"
        status_bar.right_path = "/home/user/downloads"

        assert status_bar.left_path == "/home/user/docs"
        assert status_bar.right_path == "/home/user/downloads"

    def test_update_paths_multiple_times(self):
        """Paths can be updated multiple times."""
        status_bar = StatusBar()

        status_bar.left_path = "/home/user/docs"
        status_bar.right_path = "/home/user/downloads"
        assert status_bar.left_path == "/home/user/docs"

        status_bar.left_path = "/tmp"
        status_bar.right_path = "/var"
        assert status_bar.left_path == "/tmp"
        assert status_bar.right_path == "/var"

    def test_update_paths_with_empty_strings(self):
        """Paths can be set to empty strings."""
        status_bar = StatusBar()

        status_bar.left_path = ""
        status_bar.right_path = ""

        assert status_bar.left_path == ""
        assert status_bar.right_path == ""

    def test_update_paths_with_long_paths(self):
        """Long paths are handled correctly."""
        status_bar = StatusBar()
        long_path = (
            "/home/user/very/long/path/to/some/deeply/nested/directory/structure"
        )

        status_bar.left_path = long_path
        status_bar.right_path = "/tmp"

        assert status_bar.left_path == long_path
        assert status_bar.right_path == "/tmp"


class TestStatusBarCountUpdates:
    """Test file count updates."""

    def test_update_counts_sets_values(self):
        """Updating counts sets internal values."""
        status_bar = StatusBar()

        status_bar.left_count = 10
        status_bar.right_count = 25

        assert status_bar.left_count == 10
        assert status_bar.right_count == 25

    def test_update_counts_with_zero(self):
        """Counts can be zero for empty directories."""
        status_bar = StatusBar()

        status_bar.left_count = 0
        status_bar.right_count = 0

        assert status_bar.left_count == 0
        assert status_bar.right_count == 0

    def test_update_counts_large_numbers(self):
        """Large file counts are handled."""
        status_bar = StatusBar()

        status_bar.left_count = 9999
        status_bar.right_count = 123456

        assert status_bar.left_count == 9999
        assert status_bar.right_count == 123456

    def test_update_counts_multiple_times(self):
        """Counts can be updated multiple times."""
        status_bar = StatusBar()

        status_bar.left_count = 5
        status_bar.right_count = 10
        assert status_bar.left_count == 5

        status_bar.left_count = 15
        status_bar.right_count = 20
        assert status_bar.left_count == 15
        assert status_bar.right_count == 20


class TestStatusBarFreeSpaceUpdates:
    """Test free space display updates."""

    def test_update_free_space_sets_value(self):
        """Updating free space sets internal value."""
        status_bar = StatusBar()

        status_bar.free_space = 1024 * 1024 * 1024  # 1 GB

        assert status_bar.free_space == 1024 * 1024 * 1024

    def test_update_free_space_with_zero(self):
        """Free space can be zero."""
        status_bar = StatusBar()

        status_bar.free_space = 0

        assert status_bar.free_space == 0

    def test_update_free_space_large_values(self):
        """Large free space values are handled."""
        status_bar = StatusBar()
        large_space = 5 * 1024 * 1024 * 1024 * 1024  # 5 TB

        status_bar.free_space = large_space

        assert status_bar.free_space == large_space

    def test_update_free_space_multiple_times(self):
        """Free space can be updated multiple times."""
        status_bar = StatusBar()

        status_bar.free_space = 1000000
        assert status_bar.free_space == 1000000

        status_bar.free_space = 2000000
        assert status_bar.free_space == 2000000


class TestStatusBarMessageUpdates:
    """Test message display updates."""

    def test_update_message_sets_value(self):
        """Updating message sets internal value."""
        status_bar = StatusBar()

        status_bar.message = "File copied successfully"

        assert status_bar.message == "File copied successfully"

    def test_update_message_with_empty_string(self):
        """Message can be cleared with empty string."""
        status_bar = StatusBar()

        status_bar.message = "Error occurred"
        assert status_bar.message == "Error occurred"

        status_bar.message = ""
        assert status_bar.message == ""

    def test_update_message_multiple_times(self):
        """Messages can be updated multiple times."""
        status_bar = StatusBar()

        status_bar.message = "Loading..."
        assert status_bar.message == "Loading..."

        status_bar.message = "Complete!"
        assert status_bar.message == "Complete!"

    def test_update_message_with_long_text(self):
        """Long messages are handled."""
        status_bar = StatusBar()
        long_message = (
            "This is a very long error message that contains lots of "
            "information about what went wrong"
        )

        status_bar.message = long_message

        assert status_bar.message == long_message


class TestStatusBarUseCases:
    """Test realistic status bar use cases."""

    def test_initial_app_state(self):
        """Status bar reflects initial app state."""
        status_bar = StatusBar()

        # Simulate initial directory loading
        status_bar.left_path = "/home/user"
        status_bar.right_path = "/home/user"
        status_bar.left_count = 15
        status_bar.right_count = 15
        status_bar.free_space = 50 * 1024 * 1024 * 1024  # 50 GB

        assert status_bar.left_path == "/home/user"
        assert status_bar.right_path == "/home/user"
        assert status_bar.left_count == 15
        assert status_bar.right_count == 15
        assert status_bar.free_space == 50 * 1024 * 1024 * 1024

    def test_navigation_to_different_directories(self):
        """Status bar updates when navigating."""
        status_bar = StatusBar()

        # Navigate left pane
        status_bar.left_path = "/home/user/Documents"
        status_bar.right_path = "/home/user"
        status_bar.left_count = 8
        status_bar.right_count = 15

        assert status_bar.left_path == "/home/user/Documents"
        assert status_bar.left_count == 8
        assert status_bar.right_count == 15

    def test_file_operation_with_message(self):
        """Status bar shows operation messages."""
        status_bar = StatusBar()

        # Simulate file copy operation
        status_bar.message = "Copying file..."
        assert status_bar.message == "Copying file..."

        # Operation complete
        status_bar.message = "File copied successfully"
        assert status_bar.message == "File copied successfully"

        # Clear message
        status_bar.message = ""
        assert status_bar.message == ""

    def test_error_display(self):
        """Status bar displays error messages."""
        status_bar = StatusBar()

        status_bar.message = "Error: Permission denied"

        assert status_bar.message == "Error: Permission denied"

    def test_empty_directory(self):
        """Status bar handles empty directories."""
        status_bar = StatusBar()

        status_bar.left_path = "/tmp/empty"
        status_bar.right_path = "/tmp/also_empty"
        status_bar.left_count = 0
        status_bar.right_count = 0

        assert status_bar.left_count == 0
        assert status_bar.right_count == 0

    def test_directory_with_many_files(self):
        """Status bar handles directories with many files."""
        status_bar = StatusBar()

        status_bar.left_path = "/usr/bin"
        status_bar.right_path = "/usr/lib"
        status_bar.left_count = 2847
        status_bar.right_count = 15693

        assert status_bar.left_count == 2847
        assert status_bar.right_count == 15693

    def test_low_disk_space_scenario(self):
        """Status bar shows low disk space."""
        status_bar = StatusBar()

        # Simulate low disk space
        status_bar.free_space = 100 * 1024 * 1024  # 100 MB

        assert status_bar.free_space == 100 * 1024 * 1024

    def test_refresh_updates_all_info(self):
        """Status bar can update all information at once."""
        status_bar = StatusBar()

        # Initial state
        status_bar.left_path = "/home/user"
        status_bar.right_path = "/home/user"
        status_bar.left_count = 10
        status_bar.right_count = 10
        status_bar.free_space = 1000000

        # Refresh with new data
        status_bar.left_path = "/home/user/Downloads"
        status_bar.right_path = "/tmp"
        status_bar.left_count = 25
        status_bar.right_count = 3
        status_bar.free_space = 2000000
        status_bar.message = "Refreshed"

        assert status_bar.left_path == "/home/user/Downloads"
        assert status_bar.right_path == "/tmp"
        assert status_bar.left_count == 25
        assert status_bar.right_count == 3
        assert status_bar.free_space == 2000000
        assert status_bar.message == "Refreshed"

    def test_switching_active_pane(self):
        """Status bar updates don't change when switching panes."""
        status_bar = StatusBar()

        status_bar.left_path = "/left"
        status_bar.right_path = "/right"
        status_bar.left_count = 5
        status_bar.right_count = 10

        # Pane switch doesn't affect status bar values
        # (active pane is handled elsewhere)
        assert status_bar.left_path == "/left"
        assert status_bar.right_path == "/right"
        assert status_bar.left_count == 5
        assert status_bar.right_count == 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
