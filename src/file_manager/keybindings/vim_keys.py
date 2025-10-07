"""Vim-style keybinding handling with multi-key sequences."""

import asyncio
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum


class Action(Enum):
    """Available actions that can be triggered by keybindings."""

    # Navigation
    MOVE_DOWN = "move_down"
    MOVE_UP = "move_up"
    ENTER_DIR = "enter_dir"
    PARENT_DIR = "parent_dir"
    JUMP_TOP = "jump_top"
    JUMP_BOTTOM = "jump_bottom"

    # Pane switching
    TOGGLE_PANE = "toggle_pane"
    FOCUS_LEFT = "focus_left"
    FOCUS_RIGHT = "focus_right"
    FOCUS_UP = "focus_up"
    FOCUS_DOWN = "focus_down"

    # File operations
    YANK = "yank"
    CUT = "cut"
    PASTE = "paste"
    DELETE = "delete"
    RENAME = "rename"
    NEW_DIR = "new_dir"
    NEW_FILE = "new_file"

    # Other
    REFRESH = "refresh"
    QUIT = "quit"
    CANCEL = "cancel"


@dataclass
class KeySequence:
    """Represents a key sequence state."""

    keys: list[str] = field(default_factory=list)
    timeout_task: asyncio.Task | None = None


class VimKeyHandler:
    """Handles vim-style keybindings with multi-key sequences."""

    def __init__(self, sequence_timeout_ms: int = 500):
        """
        Initialize the key handler.

        Args:
            sequence_timeout_ms: Timeout in milliseconds for multi-key sequences
        """
        self.sequence_timeout_ms = sequence_timeout_ms
        self.sequence = KeySequence()

        # Define keybindings: sequence -> action
        self.keymap: dict[tuple[str, ...], Action] = {
            # Single-key navigation
            ("j",): Action.MOVE_DOWN,
            ("k",): Action.MOVE_UP,
            ("h",): Action.PARENT_DIR,
            ("l",): Action.ENTER_DIR,
            ("-",): Action.PARENT_DIR,
            # Multi-key navigation
            ("g", "g"): Action.JUMP_TOP,
            ("G",): Action.JUMP_BOTTOM,
            # Pane switching
            ("tab",): Action.TOGGLE_PANE,
            ("ctrl+w", "h"): Action.FOCUS_LEFT,
            ("ctrl+w", "l"): Action.FOCUS_RIGHT,
            ("ctrl+w", "k"): Action.FOCUS_UP,
            ("ctrl+w", "j"): Action.FOCUS_DOWN,
            # File operations
            ("y", "y"): Action.YANK,
            ("d", "d"): Action.CUT,
            ("p",): Action.PASTE,
            ("x",): Action.DELETE,
            ("r",): Action.RENAME,
            ("m",): Action.NEW_DIR,
            ("n",): Action.NEW_FILE,
            # Other
            ("ctrl+r",): Action.REFRESH,
            ("q",): Action.QUIT,
            ("escape",): Action.CANCEL,
        }

    async def handle_key(
        self, key: str, action_callback: Callable[[Action], None]
    ) -> bool:
        """
        Handle a key press.

        Args:
            key: Key pressed (normalized)
            action_callback: Callback to execute when action is determined

        Returns:
            True if key was handled, False otherwise
        """
        # Cancel existing timeout
        if self.sequence.timeout_task:
            self.sequence.timeout_task.cancel()
            self.sequence.timeout_task = None

        # Add key to sequence
        self.sequence.keys.append(key)

        # Try to match current sequence
        current_tuple = tuple(self.sequence.keys)

        # Check for exact match
        if current_tuple in self.keymap:
            action = self.keymap[current_tuple]
            self.sequence.keys.clear()
            action_callback(action)
            return True

        # Check if current sequence is a prefix of any binding
        is_prefix = any(
            binding[: len(current_tuple)] == current_tuple for binding in self.keymap
        )

        if is_prefix:
            # Wait for more keys
            self.sequence.timeout_task = asyncio.create_task(self._timeout_sequence())
            return True
        else:
            # No match, clear sequence
            self.sequence.keys.clear()
            return False

    async def _timeout_sequence(self) -> None:
        """Timeout handler for incomplete sequences."""
        await asyncio.sleep(self.sequence_timeout_ms / 1000.0)
        # Sequence timed out, clear it
        self.sequence.keys.clear()

    def clear_sequence(self) -> None:
        """Clear the current key sequence."""
        if self.sequence.timeout_task:
            self.sequence.timeout_task.cancel()
            self.sequence.timeout_task = None
        self.sequence.keys.clear()

    def get_current_sequence(self) -> list[str]:
        """Get the current key sequence."""
        return list(self.sequence.keys)


def normalize_key(key: str) -> str:
    """
    Normalize a Textual key string to our format.

    Args:
        key: Textual key string

    Returns:
        Normalized key string
    """
    # Map some special keys (use lowercase for lookup)
    key_map = {
        "up": "k",
        "down": "j",
        "left": "h",
        "right": "l",
        "enter": "l",
        "ctrl+w": "ctrl+w",
    }

    # Check for special keys (case-insensitive)
    key_lower = key.lower()
    if key_lower in key_map:
        return key_map[key_lower]

    # For regular keys, preserve case (e.g., 'G' vs 'g')
    return key
