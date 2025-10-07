# Navigation and Keybindings

`fmv` uses a modal, Vim-like keybinding system for all navigation and file
operations. This approach minimizes the need to reach for modifier keys and
allows for fast, fluid movement.

## Basic Movement

These keys are used to move the selection cursor within the active pane's file
list.

| Key(s) | Action                            |
| ------ | --------------------------------- |
| `j`    | Move cursor down one item         |
| `k`    | Move cursor up one item           |
| `gg`   | Go to the top of the file list    |
| `G`    | Go to the bottom of the file list |

## Directory Navigation

Use these keys to move between directories.

| Key(s)        | Action                                      |
| ------------- | ------------------------------------------- |
| `l` / `Enter` | Enter the selected directory or open a file |
| `h` / `-`     | Go to the parent directory                  |

## Pane and Application Control

These keys control the application's state and panes.

| Key(s)   | Action                                        |
| -------- | --------------------------------------------- |
| `Tab`    | Switch focus between the left and right panes |
| `Ctrl+r` | Refresh the contents of the active pane       |
| `q`      | Quit the application                          |

## Scrolling

For directories with many files, you can scroll the view.

| Key(s)   | Action      |
| -------- | ----------- |
| `Ctrl+d` | Scroll down |
| `Ctrl+u` | Scroll up   |

## What's Next?

Once you're comfortable navigating, the next step is to manage your files. Learn
how in the **[File Operations](./file-operations.md)** guide.
