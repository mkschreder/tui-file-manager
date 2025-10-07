# Getting Started with File Manager

This guide will walk you through installing `fmv` from source and launching the
application.

## Prerequisites

- Python 3.10 or higher.
- `pip` and `git` installed on your system.

## Installation

Currently, `fmv` is installed directly from its source repository.

1. **Clone the Repository**: Open your terminal and clone the project from
   GitLab:

   ```bash
   git clone https://git.swedishembedded.net/tutorial/file-manager.git
   cd file-manager
   ```

1. **Install the Package**: Install `fmv` and its dependencies using `pip`. It
   is highly recommended to do this within a virtual environment.

   ```bash
   # Create and activate a virtual environment (optional but recommended)
   python -m venv .venv
   source .venv/bin/activate

   # Install the fmv package
   pip install .
   ```

   This command reads the `pyproject.toml` file and installs `fmv` as a
   command-line tool.

## Launching `fmv`

Once the installation is complete, you can run the file manager by simply typing
`fmv` in your terminal:

```bash
fmv
```

The application will launch, displaying the contents of your current directory
in the left pane and your home directory in the right pane.

### Specifying Start Paths

You can also launch `fmv` with specific paths for the left and right panes:

```bash
# Start with /var/log in the left pane and your home directory in the right
fmv /var/log

# Start with specific paths for both panes
fmv /etc /usr/share/doc
```

## Next Steps

Now that you have `fmv` running, learn how to navigate its dual-pane interface
in the **[Browsing and Panes](./browsing-and-panes.md)** guide.
