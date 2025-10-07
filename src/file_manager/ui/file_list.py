"""File list rendering with styled entries."""

from rich.console import RenderableType
from rich.table import Table
from rich.text import Text

from file_manager import DirEntryView
from file_manager.utils.helpers import format_size, format_time


def render_file_entry(
    entry: DirEntryView, selected: bool = False, active_pane: bool = False
) -> Text:
    """
    Render a single file entry with styling.

    Args:
        entry: Directory entry to render
        selected: Whether this entry is selected (cursor on it)
        active_pane: Whether this is in the active pane

    Returns:
        Rich Text object with styled entry
    """
    text = Text()

    # Selection indicator
    if selected and active_pane:
        text.append("▶ ", style="bold cyan")
    elif selected:
        text.append("▷ ", style="dim cyan")
    else:
        text.append("  ")

    # File name with appropriate styling
    name = entry.display_name

    if entry.name == "..":
        text.append(name, style="bold blue")
    elif entry.is_dir:
        text.append(name, style="bold blue")
    elif entry.is_symlink:
        text.append(name, style="cyan")
        text.append(" →", style="dim")
    elif entry.is_executable:
        text.append(name, style="bold green")
    elif entry.is_hidden:
        text.append(name, style="dim")
    else:
        text.append(name)

    return text


def render_file_list(
    entries: list[DirEntryView],
    cursor_index: int,
    scroll_offset: int,
    height: int,
    active_pane: bool = False,
) -> RenderableType:
    """
    Render a list of file entries.

    Args:
        entries: List of directory entries
        cursor_index: Index of cursor position
        scroll_offset: Scroll offset for viewport
        height: Available height for rendering
        active_pane: Whether this is the active pane

    Returns:
        Renderable for Rich/Textual
    """
    table = Table.grid(padding=0)
    table.add_column("entry", justify="left", no_wrap=False)

    if not entries:
        table.add_row(Text("(empty)", style="dim italic"))
        return table

    # Calculate visible range
    start_idx = scroll_offset
    end_idx = min(scroll_offset + height, len(entries))

    for idx in range(start_idx, end_idx):
        entry = entries[idx]
        is_selected = idx == cursor_index
        text = render_file_entry(entry, selected=is_selected, active_pane=active_pane)
        table.add_row(text)

    return table


def render_file_info(entry: DirEntryView) -> Text:
    """
    Render detailed file information.

    Args:
        entry: Directory entry

    Returns:
        Rich Text with file details
    """
    text = Text()

    text.append(entry.name, style="bold")
    text.append("\n")

    if entry.is_dir:
        text.append("Type: Directory\n", style="cyan")
    elif entry.is_symlink:
        text.append("Type: Symbolic Link\n", style="cyan")
    else:
        text.append("Type: File\n")
        text.append(f"Size: {format_size(entry.size)}\n")

    text.append(f"Modified: {format_time(entry.mtime)}\n", style="dim")

    if entry.is_executable:
        text.append("Executable: Yes\n", style="green")

    if entry.is_hidden:
        text.append("Hidden: Yes\n", style="dim")

    return text
