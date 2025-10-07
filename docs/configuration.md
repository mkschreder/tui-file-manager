# Configuration

You can customize the behavior of `fmv` by creating a configuration file named
`config.toml` in your user config directory.

- **Linux/macOS**: `~/.config/fmv/config.toml`
- **Windows**: `%APPDATA%\fmv\config.toml`

The configuration file uses the [TOML](https://toml.io/) format. Any settings
you add to this file will override the application's defaults.

## Example Configuration

Here is an example `config.toml` with all available settings explained. You
don't need to include all sections; only add the ones you want to change.

```toml
# General UI and theme settings
[ui]
# Name of the theme to use ("dark", "light", or a custom theme name)
theme = "dark"

# Path to a directory containing custom theme files (*.tcss)
# theme_path = "~/.config/fmv/themes"

# Settings related to file operations
[file_ops]
# Set to false to disable the confirmation prompt before deleting
confirm_delete = true

# Determines the delete behavior:
# "trash" - Move files to the system trash (default)
# "permanent" - Permanently delete files (use with caution!)
delete_mode = "trash"

# Miscellaneous application settings
[app]
# Timeout in seconds for multi-key sequences (e.g., "gg")
sequence_timeout = 0.5

# Default paths to open on startup
# If one path is given, it opens in the left pane
# If two are given, they open in the left and right panes respectively
# start_paths = ["~/Documents", "/var/log"]
```

## Available Settings

### `[ui]` Section

- `theme` (string): Sets the color scheme. Defaults to `"dark"`.
- `theme_path` (string): An optional path to a directory where you can store
  custom Textual CSS (`.tcss`) theme files.

### `[file_ops]` Section

- `confirm_delete` (boolean): If `true` (the default), `fmv` will ask for
  confirmation before deleting an item. Set to `false` to delete immediately.
- `delete_mode` (string): Can be `"trash"` (default) or `"permanent"`. We
  strongly recommend using `"trash"` unless you have a specific need for
  permanent deletion.

### `[app]` Section

- `sequence_timeout` (float): The maximum time in seconds allowed between key
  presses for a sequence like `gg`. Defaults to `0.5`.
- `start_paths` (array of strings): A list of one or two paths to open when
  `fmv` starts, overriding the default behavior.

## Next Steps

If you encounter any issues, check the
**[Troubleshooting](./troubleshooting.md)** guide for help.
