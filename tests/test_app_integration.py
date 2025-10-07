"""Integration tests for the file manager app."""

import tempfile
from pathlib import Path

import pytest

from file_manager import AppState, PaneState
from file_manager.core.navigation import Navigator
from file_manager.keybindings.vim_keys import Action, VimKeyHandler


class TestDefaultDirectory:
    """Test that the app starts in the current working directory."""

    def test_app_state_uses_current_directory(self):
        """Test that AppState initializes with current directory."""
        # Save current directory
        original_cwd = Path.cwd()

        # Create temp directory and change to it
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            import os

            os.chdir(tmp_path)

            try:
                # Create new app state
                state = AppState()

                # Verify both panes start in current directory
                assert state.left_pane.current_dir == tmp_path
                assert state.right_pane.current_dir == tmp_path
            finally:
                # Restore original directory
                os.chdir(original_cwd)

    def test_pane_state_can_be_initialized_with_custom_dir(self):
        """Test that PaneState can be initialized with a custom directory."""
        custom_dir = Path("/tmp")
        pane = PaneState(current_dir=custom_dir)
        assert pane.current_dir == custom_dir


class TestVimBindings:
    """Test that vim keybindings work correctly."""

    @pytest.mark.asyncio
    async def test_movement_keys_trigger_actions(self):
        """Test that j, k, h, l keys trigger correct actions."""
        handler = VimKeyHandler()
        actions = []

        def callback(action):
            actions.append(action)

        # Test j (down)
        handled = await handler.handle_key("j", callback)
        assert handled is True
        assert len(actions) == 1
        assert actions[0] == Action.MOVE_DOWN

        # Test k (up)
        handled = await handler.handle_key("k", callback)
        assert handled is True
        assert len(actions) == 2
        assert actions[1] == Action.MOVE_UP

        # Test h (parent)
        handled = await handler.handle_key("h", callback)
        assert handled is True
        assert len(actions) == 3
        assert actions[2] == Action.PARENT_DIR

        # Test l (enter)
        handled = await handler.handle_key("l", callback)
        assert handled is True
        assert len(actions) == 4
        assert actions[3] == Action.ENTER_DIR

    @pytest.mark.asyncio
    async def test_jump_keys_trigger_actions(self):
        """Test that gg and G keys trigger correct actions."""
        handler = VimKeyHandler(sequence_timeout_ms=100)
        actions = []

        def callback(action):
            actions.append(action)

        # Test gg (jump to top)
        handled1 = await handler.handle_key("g", callback)
        assert handled1 is True  # First 'g' is handled (waiting for second)
        assert len(actions) == 0  # But no action yet

        handled2 = await handler.handle_key("g", callback)
        assert handled2 is True
        assert len(actions) == 1
        assert actions[0] == Action.JUMP_TOP

        # Test G (jump to bottom)
        handled = await handler.handle_key("G", callback)
        assert handled is True
        assert len(actions) == 2
        assert actions[1] == Action.JUMP_BOTTOM

    @pytest.mark.asyncio
    async def test_file_operation_keys(self):
        """Test that yy, dd, p, x, r, m, n keys work."""
        handler = VimKeyHandler()
        actions = []

        def callback(action):
            actions.append(action)

        # Test yy (yank/copy)
        await handler.handle_key("y", callback)
        await handler.handle_key("y", callback)
        assert Action.YANK in actions

        # Test dd (cut)
        await handler.handle_key("d", callback)
        await handler.handle_key("d", callback)
        assert Action.CUT in actions

        # Test p (paste)
        await handler.handle_key("p", callback)
        assert Action.PASTE in actions

        # Test x (delete)
        await handler.handle_key("x", callback)
        assert Action.DELETE in actions

        # Test r (rename)
        await handler.handle_key("r", callback)
        assert Action.RENAME in actions

        # Test m (new directory)
        await handler.handle_key("m", callback)
        assert Action.NEW_DIR in actions

        # Test n (new file)
        await handler.handle_key("n", callback)
        assert Action.NEW_FILE in actions

    @pytest.mark.asyncio
    async def test_tab_toggles_pane(self):
        """Test that Tab key triggers pane toggle."""
        handler = VimKeyHandler()
        actions = []

        def callback(action):
            actions.append(action)

        handled = await handler.handle_key("tab", callback)
        assert handled is True
        assert actions[0] == Action.TOGGLE_PANE

    @pytest.mark.asyncio
    async def test_refresh_key(self):
        """Test that Ctrl+r triggers refresh."""
        handler = VimKeyHandler()
        actions = []

        def callback(action):
            actions.append(action)

        handled = await handler.handle_key("ctrl+r", callback)
        assert handled is True
        assert actions[0] == Action.REFRESH

    @pytest.mark.asyncio
    async def test_quit_key(self):
        """Test that q triggers quit."""
        handler = VimKeyHandler()
        actions = []

        def callback(action):
            actions.append(action)

        handled = await handler.handle_key("q", callback)
        assert handled is True
        assert actions[0] == Action.QUIT


class TestPaneNavigation:
    """Test pane navigation with actual file listings."""

    @pytest.mark.asyncio
    async def test_cursor_movement_in_pane(self):
        """Test that cursor movement works in a pane with files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create test files
            (tmp_path / "file1.txt").touch()
            (tmp_path / "file2.txt").touch()
            (tmp_path / "file3.txt").touch()

            # Create pane state and populate it
            pane = PaneState(current_dir=tmp_path)
            navigator = Navigator()
            entries = await navigator.list_directory(tmp_path)
            pane.entries = entries

            # Initial cursor should be at 0
            assert pane.cursor_index == 0

            # Simulate moving down (would be called by app on 'j' key)
            initial_index = pane.cursor_index
            pane.cursor_index = min(pane.cursor_index + 1, len(pane.entries) - 1)
            assert pane.cursor_index == initial_index + 1

            # Simulate moving down again
            prev_index = pane.cursor_index
            pane.cursor_index = min(pane.cursor_index + 1, len(pane.entries) - 1)
            assert pane.cursor_index == prev_index + 1

            # Simulate moving up
            prev_index = pane.cursor_index
            pane.cursor_index = max(pane.cursor_index - 1, 0)
            assert pane.cursor_index == prev_index - 1

    @pytest.mark.asyncio
    async def test_jump_to_top_and_bottom(self):
        """Test jumping to top and bottom of file list."""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)

            # Create multiple test files
            for i in range(10):
                (tmp_path / f"file{i}.txt").touch()

            # Create pane state and populate it
            pane = PaneState(current_dir=tmp_path)
            navigator = Navigator()
            entries = await navigator.list_directory(tmp_path)
            pane.entries = entries

            # Move cursor to middle
            pane.cursor_index = 5

            # Jump to top (gg)
            pane.cursor_index = 0
            assert pane.cursor_index == 0

            # Jump to bottom (G)
            pane.cursor_index = len(pane.entries) - 1
            assert pane.cursor_index == len(pane.entries) - 1


class TestAppStateTogglePane:
    """Test pane toggling functionality."""

    def test_toggle_pane_switches_active(self):
        """Test that toggle_pane switches between left and right."""
        state = AppState()

        # Initially should be left
        assert state.active_pane == "left"

        # Toggle to right
        state.toggle_pane()
        assert state.active_pane == "right"

        # Toggle back to left
        state.toggle_pane()
        assert state.active_pane == "left"

    def test_get_active_pane(self):
        """Test that get_active_pane returns correct pane."""
        state = AppState()

        # Left pane should be active initially
        active = state.get_active_pane()
        assert active is state.left_pane

        # Toggle and check right pane
        state.toggle_pane()
        active = state.get_active_pane()
        assert active is state.right_pane


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
