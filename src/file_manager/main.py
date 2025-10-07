"""Main entry point for the file manager application."""

import sys

from file_manager.ui.app import FileManagerApp


def main() -> None:
    """Run the file manager application."""
    try:
        app = FileManagerApp()
        app.run()
    except KeyboardInterrupt:
        print("\nExiting file manager...")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
