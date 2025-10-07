# Status and Feedback

`fmv` keeps you informed about your environment and the results of your actions
through its status bar and messaging system.

## The Status Bar

The status bar is located at the very bottom of the terminal window. It is
divided into several sections to provide at-a-glance information about the
**active pane**.

- **Current Path**: On the left, it displays the full path of the directory you
  are currently viewing.
- **File Counts**: In the middle, it shows the number of selected items, the
  total number of files, and the total number of directories in the current
  folder.
  - `1/15 files, 8 dirs` means 1 item is selected out of 15 files and 8
    directories.
- **Disk Space**: On the right, it displays the amount of free space available
  on the current filesystem.

This information updates in real-time as you navigate and select items.

## Action Feedback and Messages

When you perform an action, `fmv` provides immediate feedback in the status bar
area.

- **Success Messages**: After a successful operation (e.g., pasting a file), a
  confirmation message will appear briefly, such as
  `Pasted 1 item to /path/to/destination`.
- **Clipboard Status**: When you yank or cut a file, a message like
  `Yanked 1 item` will confirm that the item is on the clipboard.
- **Prompts and Inputs**: For actions like renaming (`r`), creating a new file
  (`n`), or creating a new directory (`m`), an input field will appear in the
  status bar, prompting you for a name.
- **Error Messages**: If an operation fails, a descriptive error message will be
  displayed, helping you understand what went wrong (e.g., `Permission denied`).

## Refreshing the View

| Key(s)   | Action                                                |
| -------- | ----------------------------------------------------- |
| `Ctrl+r` | **Refresh**: Reloads the contents of the active pane. |

This is useful if the contents of a directory have been changed by an external
process while `fmv` is running.

## Quitting the Application

| Key(s) | Action                                 |
| ------ | -------------------------------------- |
| `q`    | **Quit**: Exits the `fmv` application. |

## Next Steps

Learn how to customize `fmv`'s behavior by editing its settings in the
**[Configuration](./configuration.md)** guide.
