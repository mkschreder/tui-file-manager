# Browsing and Panes

The core of `fmv` is its dual-pane layout, which allows you to work with two
directories simultaneously. Understanding how to manage these panes is key to
using the application effectively.

## The Dual-Pane Layout

When you launch `fmv`, you'll see two vertical panes, each displaying a file
listing. This design is ideal for tasks like:

- Copying or moving files from a source directory to a destination.
- Comparing the contents of two different directories.
- Navigating one part of the filesystem while keeping another location
  accessible.

## The Active Pane

Only one pane can be "active" at a time. The active pane is where all your
actions—like navigation, file selection, and operations—will take place.

- **Visual Indicator**: The active pane is highlighted with a distinct border,
  making it easy to see where you are working.
- **Status Bar**: The status bar at the bottom of the screen always shows
  information relevant to the active pane, such as the current path and file
  counts.

## Switching Between Panes

To switch focus from one pane to the other, use the **`Tab`** key.

- Press `Tab` to make the right pane active.
- Press `Tab` again to return focus to the left pane.

You can also use `Ctrl+w` followed by a Vim-style direction key (`h`, `j`, `k`,
`l`) to switch focus, which is useful for more complex layouts in other Textual
apps.

## What's Next?

With a solid grasp of the pane system, you're ready to start moving around.
Learn all the essential keybindings in the
**[Navigation and Keybindings](./navigation-and-keybindings.md)** guide.
