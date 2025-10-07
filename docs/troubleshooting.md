# Troubleshooting and FAQ

This page lists common issues and frequently asked questions about `fmv`.

## Common Issues

### 1. The application fails to start

- **Check your Python version**: Ensure you are running Python 3.10 or newer
  (`python --version`).
- **Check your installation**: Make sure `fmv` was installed correctly. Try
  reinstalling it from the source directory (`pip install .`). If you used a
  virtual environment, ensure it is activated.

### 2. Keybindings are not responding

- **Check for key sequence timeouts**: For multi-key bindings like `gg`, you
  must press the keys in quick succession. If you wait too long, the input will
  be ignored. You can adjust this timing with the `sequence_timeout` setting in
  your `config.toml`.
- **Terminal emulator issues**: Some terminal emulators may intercept certain
  key combinations. Try a different terminal to see if the problem persists.

### 3. Files are not being deleted permanently

- This is the default behavior. `fmv` uses the system trash to be safe. To
  change this, set `delete_mode = "permanent"` in your `config.toml`. Use this
  with caution, as it will permanently erase files.

### 4. Custom themes are not loading

- Ensure the `theme_path` in your `config.toml` points to the correct directory.
- Verify that your theme files have a `.tcss` extension and contain valid
  Textual CSS.

## Frequently Asked Questions (FAQ)

### Q: Why use Vim keybindings?

A: Vim keybindings allow for "modal" editing, which means the keys have
different functions depending on the current mode. In `fmv`, this allows for
powerful actions without complex `Ctrl` or `Alt` combinations, leading to
faster, more ergonomic navigation for users familiar with the paradigm.

### Q: Can I use the mouse?

A: `fmv` is designed primarily for keyboard use. While the underlying Textual
framework has mouse support, the core interactions in `fmv` are optimized for
keybindings.

### Q: How can I contribute or report a bug?

A: We welcome contributions! Please visit the
[project repository on GitLab](https://git.swedishembedded.net/tutorial/file-manager)
to open an issue or submit a merge request.
