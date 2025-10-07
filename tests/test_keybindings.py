"""Tests for keybinding functionality."""

import pytest

from file_manager.keybindings.vim_keys import Action, VimKeyHandler, normalize_key


def test_normalize_key():
    """Test key normalization."""
    assert normalize_key("j") == "j"
    assert normalize_key("J") == "J"  # Preserve uppercase for keys like 'G'
    assert normalize_key("G") == "G"  # Important for jump to bottom
    assert normalize_key("up") == "k"
    assert normalize_key("down") == "j"
    assert normalize_key("left") == "h"
    assert normalize_key("right") == "l"
    assert normalize_key("enter") == "l"


@pytest.mark.asyncio
async def test_single_key_binding():
    """Test single key bindings."""
    handler = VimKeyHandler()
    actions = []

    def callback(action):
        actions.append(action)

    # Test single key
    await handler.handle_key("j", callback)
    assert len(actions) == 1
    assert actions[0] == Action.MOVE_DOWN

    # Test another single key
    await handler.handle_key("k", callback)
    assert len(actions) == 2
    assert actions[1] == Action.MOVE_UP


@pytest.mark.asyncio
async def test_multi_key_sequence():
    """Test multi-key sequences."""
    handler = VimKeyHandler(sequence_timeout_ms=100)
    actions = []

    def callback(action):
        actions.append(action)

    # Test 'gg' sequence
    handled1 = await handler.handle_key("g", callback)
    assert handled1 is True
    assert len(actions) == 0  # No action yet

    handled2 = await handler.handle_key("g", callback)
    assert handled2 is True
    assert len(actions) == 1
    assert actions[0] == Action.JUMP_TOP


@pytest.mark.asyncio
async def test_sequence_timeout():
    """Test sequence timeout."""
    handler = VimKeyHandler(sequence_timeout_ms=50)
    actions = []

    def callback(action):
        actions.append(action)

    # Start sequence
    await handler.handle_key("g", callback)
    assert len(actions) == 0

    # Wait for timeout
    import asyncio

    await asyncio.sleep(0.1)

    # Sequence should be cleared
    assert len(handler.get_current_sequence()) == 0


@pytest.mark.asyncio
async def test_clear_sequence():
    """Test clearing sequences."""
    handler = VimKeyHandler()
    actions = []

    def callback(action):
        actions.append(action)

    # Start sequence
    await handler.handle_key("g", callback)
    assert len(handler.get_current_sequence()) == 1

    # Clear it
    handler.clear_sequence()
    assert len(handler.get_current_sequence()) == 0


@pytest.mark.asyncio
async def test_jump_to_bottom():
    """Test uppercase G for jump to bottom."""
    handler = VimKeyHandler()
    actions = []

    def callback(action):
        actions.append(action)

    # Test 'G' (uppercase) for jump to bottom
    await handler.handle_key("G", callback)
    assert len(actions) == 1
    assert actions[0] == Action.JUMP_BOTTOM


@pytest.mark.asyncio
async def test_file_operations_keys():
    """Test file operation keybindings."""
    handler = VimKeyHandler()
    actions = []

    def callback(action):
        actions.append(action)

    # Test yank (copy)
    await handler.handle_key("y", callback)
    await handler.handle_key("y", callback)
    assert actions[-1] == Action.YANK

    # Test cut
    await handler.handle_key("d", callback)
    await handler.handle_key("d", callback)
    assert actions[-1] == Action.CUT

    # Test paste
    await handler.handle_key("p", callback)
    assert actions[-1] == Action.PASTE

    # Test delete
    await handler.handle_key("x", callback)
    assert actions[-1] == Action.DELETE
