# File Operations

`fmv` provides a powerful set of keybindings for managing files and directories,
centered around a "yank, cut, paste" model similar to Vim.

## Clipboard: Yank (Copy) and Cut

| Key(s) | Action                                                                   |
| ------ | ------------------------------------------------------------------------ |
| `yy`   | **Yank** (Copy): Copies the selected file or directory to the clipboard. |
| `dd`   | **Cut**: Marks the selected file or directory for a move operation.      |

When you yank an item, it remains in its original location. When you cut an
item, it is not moved until you paste it.

## Paste

| Key(s) | Action                                                                                       |
| ------ | -------------------------------------------------------------------------------------------- |
| `p`    | **Paste**: Pastes the item from the clipboard into the current directory of the active pane. |

- If the clipboard holds a **yanked** item, pasting creates a copy in the
  destination.
- If the clipboard holds a **cut** item, pasting moves the original item to the
  destination.

## Delete

| Key(s) | Action                                              |
| ------ | --------------------------------------------------- |
| `x`    | **Delete**: Deletes the selected file or directory. |

By default, `fmv` moves deleted items to the system's **trash** or **recycling
bin**. This is a safety feature to prevent accidental data loss. You can disable
this behavior in the configuration file. A confirmation prompt will appear
before any delete action.

## Rename

| Key(s) | Action                                                                          |
| ------ | ------------------------------------------------------------------------------- |
| `r`    | **Rename**: Prompts you to enter a new name for the selected file or directory. |

An input box will appear in the status bar. Type the new name and press `Enter`
to confirm, or `Escape` to cancel.

## Create New File or Directory

| Key(s) | Action                                                           |
| ------ | ---------------------------------------------------------------- |
| `n`    | **New File**: Prompts for a name to create a new, empty file.    |
| `m`    | **New Directory**: Prompts for a name to create a new directory. |

## Next Steps

See how `fmv` provides feedback on these actions in the
**[Status and Feedback](./status-and-feedback.md)** guide.
