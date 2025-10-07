# File Manager (fmv) - Overview

Welcome to File Manager (`fmv`), a fast and lightweight dual-pane file manager
that runs in your terminal. Inspired by classic tools like Vim and Midnight
Commander, `fmv` is designed for keyboard-driven, efficient file navigation and
management.

## What is `fmv`?

`fmv` provides a simple yet powerful interface for interacting with your
filesystem. Its key features include:

- **Dual-Pane Layout**: View two directories side-by-side, making it easy to
  copy, move, and compare files and folders.
- **Vim-Style Keybindings**: Navigate and perform actions using familiar Vim
  keys (`j`, `k`, `h`, `l`, `yy`, `dd`, `p`).
- **Fast and Responsive**: Built with Python and the
  [Textual](https://textual.textualize.io/) framework, `fmv` is snappy and
  resource-friendly.
- **User-Friendly Feedback**: A clear status bar provides constant feedback on
  your location, file counts, and actions.
- **Safe by Default**: Deletions use the system trash, and confirmations prevent
  accidental data loss.

## Quick Start

1. **Launch `fmv`**:

   ```bash
   fmv
   ```

1. **Navigate**:

   - Use `j` and `k` to move up and down.
   - Press `Tab` to switch between the left and right panes.
   - Press `l` or `Enter` to enter a directory.
   - Press `h` to go to the parent directory.

1. **Perform Actions**:

   - `yy`: Yank (copy) a file or directory.
   - `dd`: Cut a file or directory.
   - `p`: Paste the yanked/cut item into the current directory.
   - `x`: Delete an item (with confirmation).

1. **Quit**:

   - Press `q` to exit the application.

Ready to dive deeper? Head to the **[Getting Started](./getting-started.md)**
guide to learn how to install and configure `fmv`.
