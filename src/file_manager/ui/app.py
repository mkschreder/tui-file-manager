"""Main Textual application."""

import asyncio
from pathlib import Path

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.widgets import Header, Input

from file_manager import AppState
from file_manager.core.clipboard import Clipboard
from file_manager.core.file_ops import FileOperations
from file_manager.core.navigation import Navigator
from file_manager.keybindings.vim_keys import Action, VimKeyHandler, normalize_key
from file_manager.ui.panels import FilePanel
from file_manager.ui.status_bar import StatusBar
from file_manager.utils.helpers import format_error


class FileManagerApp(App):
    """Main file manager application."""

    CSS = """
    Screen {
        layout: vertical;
    }

    #main_container {
        layout: horizontal;
        height: 1fr;
    }

    FilePanel {
        width: 1fr;
        height: 1fr;
    }

    #status_bar {
        dock: bottom;
        height: 1;
        background: $surface;
    }

    #command_line {
        dock: bottom;
        height: 1;
        background: $surface;
    }

    Input {
        border: none;
    }
    """

    TITLE = "File Manager (fmv)"

    # Declare bindings to capture keys (but route through VimKeyHandler)
    # show=False means they won't appear in footer
    BINDINGS = [
        # Navigation keys
        Binding("j", "vim_key('j')", "Down", show=False),
        Binding("k", "vim_key('k')", "Up", show=False),
        Binding("h", "vim_key('h')", "Left", show=False),
        Binding("l", "vim_key('l')", "Right", show=False),
        Binding("g", "vim_key('g')", "Go", show=False),
        Binding("G", "vim_key('G')", "Bottom", show=False),
        Binding("-", "vim_key('-')", "Parent", show=False),
        # File operations
        Binding("y", "vim_key('y')", "Yank", show=False),
        Binding("d", "vim_key('d')", "Delete/Cut", show=False),
        Binding("p", "vim_key('p')", "Paste", show=False),
        Binding("x", "vim_key('x')", "Delete", show=False),
        Binding("r", "vim_key('r')", "Rename", show=False),
        Binding("m", "vim_key('m')", "Make dir", show=False),
        Binding("n", "vim_key('n')", "New file", show=False),
        # Other keys
        Binding("tab", "vim_key('tab')", "Toggle Pane", show=False),
        Binding("ctrl+r", "vim_key('ctrl+r')", "Refresh", show=False),
        Binding("ctrl+w", "vim_key('ctrl+w')", "Pane", show=False),
        Binding("q", "vim_key('q')", "Quit", show=False),
        Binding("escape", "vim_key('escape')", "Cancel", show=False),
        # Arrow keys
        Binding("up", "vim_key('up')", "", show=False),
        Binding("down", "vim_key('down')", "", show=False),
        Binding("left", "vim_key('left')", "", show=False),
        Binding("right", "vim_key('right')", "", show=False),
        Binding("enter", "vim_key('enter')", "", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.state = AppState()
        self.navigator = Navigator()
        self.file_ops = FileOperations()
        self.clipboard_manager = Clipboard(self.state.clipboard)
        self.key_handler = VimKeyHandler()
        self.left_panel: FilePanel | None = None
        self.right_panel: FilePanel | None = None
        self.status_bar: StatusBar | None = None
        self.command_input: Input | None = None
        self.command_callback: callable | None = None
        self.input_mode = False

    def compose(self) -> ComposeResult:
        """Compose the UI."""
        yield Header()

        with Container(id="main_container"):
            self.left_panel = FilePanel("left", self.state.left_pane, id="left_panel")
            self.right_panel = FilePanel(
                "right", self.state.right_pane, id="right_panel"
            )
            yield self.left_panel
            yield self.right_panel

        self.status_bar = StatusBar(id="status_bar")
        yield self.status_bar

        self.command_input = Input(placeholder="Command...", id="command_line")
        self.command_input.display = False
        yield self.command_input

        # Footer removed - not needed without BINDINGS

    async def on_mount(self) -> None:
        """Handle mount event."""
        # Load initial directories
        await self._refresh_pane("left")
        await self._refresh_pane("right")
        self._update_active_pane()
        self._update_status_bar()

        # Start periodic status updates
        self.set_interval(1.0, self._update_status_bar)

    async def action_vim_key(self, key: str) -> None:
        """
        Action handler for vim keys.
        Routes keys through VimKeyHandler for multi-key sequence support.
        """
        # Don't process if in input mode
        if self.input_mode:
            return

        # Normalize the key
        normalized = normalize_key(key)

        # Handle through vim key handler
        await self.key_handler.handle_key(normalized, self._handle_action)

    def _handle_action(self, action: Action) -> None:
        """Handle an action from keybindings."""
        # Schedule async action handler
        asyncio.create_task(self._execute_action(action))

    async def _execute_action(self, action: Action) -> None:
        """Execute an action asynchronously."""
        try:
            active_panel = self._get_active_panel()

            if action == Action.MOVE_DOWN:
                active_panel.move_cursor_down()

            elif action == Action.MOVE_UP:
                active_panel.move_cursor_up()

            elif action == Action.JUMP_TOP:
                active_panel.jump_to_top()

            elif action == Action.JUMP_BOTTOM:
                active_panel.jump_to_bottom()

            elif action == Action.PARENT_DIR:
                await self._go_to_parent()

            elif action == Action.ENTER_DIR:
                await self._enter_selected()

            elif action == Action.TOGGLE_PANE:
                self.state.toggle_pane()
                self._update_active_pane()

            elif action in (
                Action.FOCUS_LEFT,
                Action.FOCUS_RIGHT,
                Action.FOCUS_UP,
                Action.FOCUS_DOWN,
            ):
                self._focus_pane(action)

            elif action == Action.YANK:
                await self._yank_selected()

            elif action == Action.CUT:
                await self._cut_selected()

            elif action == Action.PASTE:
                await self._paste()

            elif action == Action.DELETE:
                await self._delete_selected()

            elif action == Action.RENAME:
                await self._rename_selected()

            elif action == Action.NEW_DIR:
                await self._create_directory()

            elif action == Action.NEW_FILE:
                await self._create_file()

            elif action == Action.REFRESH:
                await self._refresh_active_pane()

            elif action == Action.QUIT:
                self.exit()

            elif action == Action.CANCEL:
                self._cancel_input()

        except Exception as e:
            self._show_message(f"Error: {format_error(e)}", error=True)

    def _get_active_panel(self) -> FilePanel:
        """Get the active panel widget."""
        return self.left_panel if self.state.active_pane == "left" else self.right_panel

    def _update_active_pane(self) -> None:
        """Update visual indication of active pane."""
        if self.left_panel and self.right_panel:
            self.left_panel.is_active = self.state.active_pane == "left"
            self.right_panel.is_active = self.state.active_pane == "right"
            self.left_panel.refresh()
            self.right_panel.refresh()

            # Set focus to the active panel
            active_panel = self._get_active_panel()
            if active_panel:
                active_panel.focus()

    def _focus_pane(self, action: Action) -> None:
        """Focus a pane based on action."""
        if action == Action.FOCUS_LEFT:
            self.state.active_pane = "left"
        elif action == Action.FOCUS_RIGHT:
            self.state.active_pane = "right"
        self._update_active_pane()

    async def _refresh_pane(self, pane: str) -> None:
        """Refresh a pane's directory listing."""
        pane_state = self.state.left_pane if pane == "left" else self.state.right_pane
        entries = await self.navigator.list_directory(pane_state.current_dir)
        pane_state.entries = entries
        pane_state.clamp_cursor()

        panel = self.left_panel if pane == "left" else self.right_panel
        if panel:
            panel.update_display()

    async def _refresh_active_pane(self) -> None:
        """Refresh the active pane."""
        await self._refresh_pane(self.state.active_pane)
        self._show_message("Refreshed")

    async def _go_to_parent(self) -> None:
        """Navigate to parent directory."""
        active_pane = self.state.get_active_pane()
        parent = await self.navigator.get_parent_directory(active_pane.current_dir)
        if parent:
            active_pane.current_dir = parent
            await self._refresh_pane(self.state.active_pane)
            self._show_message(f"Changed to {parent}")

    async def _enter_selected(self) -> None:
        """Enter the selected directory or file."""
        active_pane = self.state.get_active_pane()
        selected = active_pane.get_selected_entry()

        if not selected:
            return

        if selected.is_dir:
            new_dir, error = await self.navigator.change_directory(
                active_pane.current_dir, selected.name
            )
            if new_dir:
                active_pane.current_dir = new_dir
                active_pane.cursor_index = 0
                active_pane.scroll_offset = 0
                await self._refresh_pane(self.state.active_pane)
                self._show_message(f"Entered {selected.name}")
            else:
                self._show_message(error or "Cannot enter directory", error=True)
        else:
            self._show_message(f"File: {selected.name}")

    async def _yank_selected(self) -> None:
        """Yank (copy) the selected item."""
        active_pane = self.state.get_active_pane()
        selected = active_pane.get_selected_entry()

        if selected and selected.name != "..":
            self.clipboard_manager.yank([selected.path])
            self._show_message(f"Yanked: {selected.name}")

    async def _cut_selected(self) -> None:
        """Cut the selected item."""
        active_pane = self.state.get_active_pane()
        selected = active_pane.get_selected_entry()

        if selected and selected.name != "..":
            self.clipboard_manager.cut([selected.path])
            self._show_message(f"Cut: {selected.name}")

    async def _paste(self) -> None:
        """Paste clipboard items to current directory."""
        if self.clipboard_manager.is_empty():
            self._show_message("Clipboard is empty", error=True)
            return

        active_pane = self.state.get_active_pane()
        target_dir = active_pane.current_dir

        for item in self.clipboard_manager.get_items():
            target_path = target_dir / item.name

            if self.clipboard_manager.is_yank_mode():
                # Copy
                if item.is_dir():
                    success, errors = await self.file_ops.copy_directory(
                        item, target_path
                    )
                    if not success:
                        self._show_message(
                            f"Copy failed: {errors[0] if errors else 'Unknown error'}",
                            error=True,
                        )
                    else:
                        self._show_message(f"Copied: {item.name}")
                else:
                    success, error = await self.file_ops.copy_file(item, target_path)
                    if not success:
                        self._show_message(f"Copy failed: {error}", error=True)
                    else:
                        self._show_message(f"Copied: {item.name}")
            else:
                # Move
                success, error = await self.file_ops.move(item, target_path)
                if not success:
                    self._show_message(f"Move failed: {error}", error=True)
                else:
                    self._show_message(f"Moved: {item.name}")

        # Clear clipboard if cut mode
        if self.clipboard_manager.is_cut_mode():
            self.clipboard_manager.clear()

        # Refresh both panes
        await self._refresh_pane("left")
        await self._refresh_pane("right")

    async def _delete_selected(self) -> None:
        """Delete the selected item."""
        active_pane = self.state.get_active_pane()
        selected = active_pane.get_selected_entry()

        if not selected or selected.name == "..":
            return

        # Simple confirmation (in a real app, use a dialog)
        self._show_message(f"Delete {selected.name}? (not confirmed in this version)")

        success, error = await self.file_ops.delete(selected.path, use_trash=True)
        if success:
            await self._refresh_pane(self.state.active_pane)
            self._show_message(f"Deleted: {selected.name}")
        else:
            self._show_message(f"Delete failed: {error}", error=True)

    async def _rename_selected(self) -> None:
        """Rename the selected item."""
        active_pane = self.state.get_active_pane()
        selected = active_pane.get_selected_entry()

        if not selected or selected.name == "..":
            return

        # Show input for new name
        await self._show_input(
            f"Rename '{selected.name}' to:",
            lambda new_name: self._do_rename(selected.path, new_name),
        )

    async def _do_rename(self, path: Path, new_name: str) -> None:
        """Perform the rename operation."""
        if not new_name:
            return

        success, error, new_path = await self.file_ops.rename(path, new_name)
        if success:
            await self._refresh_pane(self.state.active_pane)
            self._show_message(f"Renamed to: {new_name}")
        else:
            self._show_message(f"Rename failed: {error}", error=True)

    async def _create_directory(self) -> None:
        """Create a new directory."""
        active_pane = self.state.get_active_pane()

        await self._show_input(
            "New directory name:",
            lambda name: self._do_create_directory(active_pane.current_dir, name),
        )

    async def _do_create_directory(self, parent: Path, name: str) -> None:
        """Perform the directory creation."""
        if not name:
            return

        success, error = await self.file_ops.create_directory(parent, name)
        if success:
            await self._refresh_pane(self.state.active_pane)
            self._show_message(f"Created directory: {name}")
        else:
            self._show_message(f"Create failed: {error}", error=True)

    async def _create_file(self) -> None:
        """Create a new file."""
        active_pane = self.state.get_active_pane()

        await self._show_input(
            "New file name:",
            lambda name: self._do_create_file(active_pane.current_dir, name),
        )

    async def _do_create_file(self, parent: Path, name: str) -> None:
        """Perform the file creation."""
        if not name:
            return

        success, error = await self.file_ops.create_file(parent, name)
        if success:
            await self._refresh_pane(self.state.active_pane)
            self._show_message(f"Created file: {name}")
        else:
            self._show_message(f"Create failed: {error}", error=True)

    async def _show_input(self, prompt: str, callback: callable) -> None:
        """Show input field for user input."""
        if self.command_input:
            self.command_input.placeholder = prompt
            self.command_input.value = ""
            self.command_input.display = True
            self.command_input.focus()
            self.input_mode = True
            self.command_callback = callback

    def _cancel_input(self) -> None:
        """Cancel input mode."""
        if self.command_input:
            self.command_input.display = False
            self.input_mode = False
            self.command_callback = None

    @on(Input.Submitted)
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission."""
        if self.command_callback:
            await self.command_callback(event.value)
        self._cancel_input()

    def _show_message(self, message: str, error: bool = False) -> None:
        """Show a message in the status bar."""
        if self.status_bar:
            self.status_bar.update_message(message)

    def _update_status_bar(self) -> None:
        """Update the status bar with current info."""
        if self.status_bar:
            self.status_bar.update_paths(
                str(self.state.left_pane.current_dir),
                str(self.state.right_pane.current_dir),
            )
            self.status_bar.update_counts(
                len(self.state.left_pane.entries), len(self.state.right_pane.entries)
            )

            # Update free space for active pane
            active_pane = self.state.get_active_pane()
            asyncio.create_task(self._update_disk_usage(active_pane.current_dir))

    async def _update_disk_usage(self, path: Path) -> None:
        """Update disk usage display."""
        total, used, free = await self.file_ops.get_disk_usage(path)
        if self.status_bar:
            self.status_bar.update_free_space(free)
