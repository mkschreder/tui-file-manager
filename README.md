# File Manager (fmv)

A console-based TUI file manager inspired by Midnight Commander, with vim- style
navigation for power users.

<p align="center">
  <a href="https://www.youtube.com/watch?v=zoeViZsqZ1Q" target="_blank">
    <img src="https://img.youtube.com/vi/zoeViZsqZ1Q/hqdefault.jpg" alt="YouTube Video" style="max-width: 100%; border-radius: 8px;">
  </a>
</p>
<p align="center">
  <a href="https://www.youtube.com/watch?v=zoeViZsqZ1Q" target="_blank">
    ▶️ Watch demo on YouTube
  </a>
</p>

## Features

- **Dual-pane browsing** with clear active-pane focus
- **Vim-style navigation** (h/j/k/l, gg/G, multi-key sequences)
- **File operations**: copy, move, delete, rename, mkdir, new file
- **Real-time feedback** via status bar and command line
- **Async I/O** for responsive UI, even with large directories
- **Cross-platform** support (Linux, macOS, Windows)
- **Safe operations** with confirmations and trash support

## Installation

### From source

```bash
# Clone the repository
cd file-manager

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dev dependencies
pip install -e ".[dev]"
```

## Usage

Launch the file manager:

```bash
fmv
```

Or run directly:

```bash
python -m file_manager
```

## Keybindings

### Normal Mode

**Navigation:**

- `j` / `k` - Move down / up
- `h` - Go to parent directory
- `l` - Enter directory or open file
- `gg` - Jump to top of list
- `G` - Jump to bottom of list
- `-` - Go to parent directory (alternative to `h`)

**Pane Switching:**

- `Tab` - Toggle between left and right panes
- `Ctrl+w h/j/k/l` - Focus left/down/up/right panel

**File Operations:**

- `yy` - Yank (copy) selected file/directory
- `dd` - Cut selected file/directory
- `p` - Paste yanked/cut item to current directory
- `x` - Delete file/directory (with confirmation)
- `r` - Rename selected file/directory
- `m` - Create new directory
- `n` - Create new file

**Other:**

- `Ctrl+r` - Refresh current pane
- `q` - Quit (confirms if jobs are running)

## Architecture

The application follows SOLID principles with clear separation of concerns:

- **UI Layer** (Textual): Panels, status bar, command line interface
- **State Layer**: Active pane, directories, clipboard, jobs
- **Controller**: Key sequence interpretation and intent dispatch
- **Core Services**: Async file operations with thread offloading

## Development

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
# Install pre-commit hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

### Development Script

```bash
./scripts/dev_run.sh
```

## Configuration

Optional `config.toml` can be placed in the project root:

```toml
[ui]
theme = "default"
confirm_delete = true
delete_mode = "trash"  # or "permanent"

[keybindings]
sequence_timeout_ms = 500

[paths]
left_pane_start = "~"
right_pane_start = "~"
```

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please ensure:

1. Tests pass (`pytest`)
1. Code is formatted (`black`, `ruff`)
1. Markdown is wrapped at 80 columns (`mdformat`)

## Future Enhancements

- Network mounts (SFTP, SMB)
- Archive browsing (zip, tar)
- Built-in file viewers/editors
- Customizable themes
- Plugin system
