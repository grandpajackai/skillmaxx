# Filesystem MCP Server

Node.js server implementing Model Context Protocol (MCP) for filesystem operations.

Published on npm as [`@modelcontextprotocol/server-filesystem`](https://www.npmjs.com/package/@modelcontextprotocol/server-filesystem).

## Features

- Read/write files
- Create/list/delete directories
- Move files/directories
- Search files
- Get file metadata
- Directory access control from command-line arguments, with [Roots](https://modelcontextprotocol.io/docs/learn/client-concepts#roots) as a deprecated, 2025-era convenience
- Serves both protocol eras on stdio: 2026-07-28 clients (`server/discover`, no handshake) and 2025-era clients (`initialize`)

## Directory Access Control

The server may touch only its **allowed directories**. Pass them on the command line. A 2025-era client that supports [Roots](https://modelcontextprotocol.io/docs/learn/client-concepts#roots) can also replace them at runtime, but Roots is [deprecated as of protocol version 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/deprecated) and a 2026-07-28 connection cannot use it.

### Method 1: Command-line Arguments (Recommended)

Specify Allowed directories when starting the server:

```bash
mcp-server-filesystem /path/to/dir1 /path/to/dir2
```

Options may come before, between or after the directories: `--read-only`, `--read-only-dir <path>` (both below) and `--confine-roots` (under Method 2).

This is the only method that works on every protocol version, so it is the one to use.

Each directory, including one given with `--read-only-dir`, must have a path that is valid UTF-8 text: as given, once made absolute (a relative path against the working directory, `~` against the home directory), and once symlinks in it are resolved. The server refuses to start when one does not (its path holds bytes that are not valid UTF-8, or the replacement character U+FFFD), naming the argument, because it could not tell which directory was meant. Rename the directory, and any directory above it, so that its whole path is valid UTF-8; a symlink to it with a valid name is refused too, since its target is resolved.

### Read-only Mode

Add `--read-only` to serve only the tools that cannot change the filesystem:

```bash
mcp-server-filesystem --read-only /path/to/dir1 /path/to/dir2
```

The server then registers only the tools annotated `readOnlyHint: true` in the [Tool annotations](#tool-annotations-mcp-hints) table, the ones that read and list. Every tool not annotated `readOnlyHint: true`, that is every tool that writes (such as `write_file` and `edit_file`), is left out, so a client never lists it and a call to it fails as an unknown tool. A tool added later follows the same rule through its annotation. The server enforces this, whatever the client is configured to allow, and it works the same with `npx` as with Docker. It applies on both protocol eras, and to directories that come from a client's Roots.

The flag may appear anywhere among the arguments. `--` ends the options, so a directory literally named `--read-only` can be given after it.

Read-only mode covers every allowed directory. To make only some of them read-only, use `--read-only-dir` below.

#### Read-only directories

Add `--read-only-dir <path>` to make one directory read-only while the others stay writable. Repeat it for each directory to protect:

```bash
mcp-server-filesystem --read-only-dir /path/to/reference /path/to/workspace
```

- A read-only directory is an allowed directory too, so it need not also be listed on its own.
- Every write tool (`write_file`, `append_file`, `edit_file`, `create_directory`, `move_file` and `copy_file`) stays listed, since the other directories are writable, but refuses a target inside a read-only directory with an error such as `Access denied - read-only directory: /path/to/reference/notes.md is in /path/to/reference, which the server was started with --read-only-dir`. `move_file` is refused when either its source or its destination is inside one or contains one, so a protected directory cannot be carried away by moving its parent; `copy_file` may copy out of one, never into it. `edit_file` is refused there even with `dryRun`.
- The check runs on a path's resolved location, so a symlink in a writable directory cannot route a write into a read-only one, and it follows the directory itself, not only its path. A read-only directory must therefore exist when the server starts: one that cannot be resolved (missing, not a directory, or a dangling symlink) stops the server from starting, rather than leaving a path it could not pin down writable.
- The server keeps each read-only directory open while it runs, so the volume it is on cannot be unmounted until the server stops.
- A path inside any read-only directory is refused, so a directory nested inside a read-only one is read-only too, even if it is also given as a writable directory.
- The marking is fixed at startup and holds on both protocol eras. A 2025-era client's Roots can replace the allowed directories (see Method 2), but Roots say nothing about writing, so they never lift it: a write into a read-only directory is refused whichever directories are in force, with or without `--confine-roots`.
- `list_allowed_directories` lists the read-only directories after the allowed ones, and the server logs them to stderr at startup.

The option may appear anywhere among the arguments, and takes the next argument as its directory, whatever it is. `--` ends the options, so after it `--read-only-dir` is a directory name. With `--read-only` as well, every write tool is withheld anyway. For defence in depth, make the protected directories read-only at the operating-system level as well, with file permissions or, with Docker, a bind mount's `ro` flag.

### Method 2: MCP Roots (Deprecated, 2025-era clients only)

A client that connects with a 2025-era protocol version (the `initialize` handshake) and supports [Roots](https://modelcontextprotocol.io/docs/learn/client-concepts#roots) can dynamically update the Allowed directories.

Roots notified by Client to Server, completely replace any server-side Allowed directories when provided.

#### Confining Roots to the command-line directories

To keep a client's Roots inside the directories you gave on the command line, add `--confine-roots`:

```bash
mcp-server-filesystem --confine-roots /path/to/dir1 /path/to/dir2
```

The client's Roots can then narrow the command-line directories but never replace or widen them. The server allows the overlap of the two:

- A root inside a command-line directory is allowed as given, so a client can narrow access to one project.
- A root that contains a command-line directory (for example `/`) is narrowed to that directory.
- A root outside every command-line directory is ignored and logged. If every root is ignored, the server treats the update as one with no valid roots: before any root has been in force the command-line directories stay; once one has, access is revoked until the client exposes a root inside them again.

This suits an operator who decides what may be shared (the command line) while letting a client say what it wants to work on (its Roots), and it keeps a client from discarding the command-line directories by advertising its working directory. Without command-line directories the flag has no effect, and the server warns at startup. Without the flag, Roots replace the command-line directories as described above.

A Root reached through a symlink is allowed in both its advertised form and its resolved form, as a command-line directory is: a Root of `file:///tmp/project` on macOS allows `/tmp/project` and `/private/tmp/project`. Every requested path is still resolved and checked against the resolved directories, so a symlink inside a Root that points outside it is refused. A path refused for leaving the allowed directories, directly or through a symlink, is answered with `Access denied - path outside allowed directories: <path> not in <directories>`, naming the path as it was requested, never where it leads.

**Important**: If server starts without command-line arguments AND a 2025-era client doesn't support roots protocol, the server fails at initialization: it logs the reason to stderr, closes the connection and exits with status 1. A client that supports roots but provides none (or none that are valid) keeps the connection, with no allowed directories until it sends `roots/list_changed` with valid roots.

The 2026-07-28 protocol has no `initialize` handshake and no server-to-client `roots/list` request, so a 2026-07-28 client's roots are never asked for: the command-line directories are the whole allow-list. A server started with none answers every tool call on such a connection with an error saying so.

### How It Works

The server's directory access control follows this flow:

1. **Server Startup**
   - Server starts with directories from command-line arguments (if provided)
   - If no arguments provided, server starts with empty allowed directories

2. **Client Connection**
   - The client's first message picks the protocol era of the connection
   - A **2026-07-28** client sends `server/discover` (or any request carrying the per-request `_meta` envelope): the server uses the command-line directories, and steps 3 and 4 do not apply
   - A **2025-era** client sends `initialize` with its capabilities, and the server checks whether it supports roots (`capabilities.roots`)
3. **Roots Protocol Handling** (2025-era clients that support roots)
   - **On initialization**: Server requests roots from client via `roots/list`
   - Client responds with its configured roots
   - Server replaces ALL allowed directories with client's roots (with `--confine-roots`, with their overlap with the command-line directories)
   - Tool calls that arrive before the initial roots are loaded wait for them, so they are checked against the client's roots
   - **On runtime updates**: Client can send `notifications/roots/list_changed`
   - Server requests updated roots and replaces allowed directories again
   - Tool calls that arrive while an update is being fetched wait for it, so none runs against a root the client has just withdrawn
   - Once the client's roots are in force, an update with no valid roots revokes access: every path is refused ("Access denied - no allowed directories") until the client exposes a root again. Before any root has been in force, such an update keeps the command-line directories

4. **Fallback Behavior** (2025-era clients that don't support roots)
   - Server continues using command-line directories only
   - No dynamic updates possible
   - With no command-line directories either, the server logs an error, closes the connection and exits with status 1

5. **Access Control**
   - All filesystem operations are restricted to allowed directories
   - Use `list_allowed_directories` tool to see current directories
   - The server also logs the effective allowed directories to stderr, with where they came from (the command line, or the client's Roots and whether those replaced the command-line directories), at startup and whenever they change: after `initialize`, after each Roots update, and when a withdrawal leaves none. For example:
     ```
     Effective allowed directories (from the client's Roots, which replaced the command-line directories):
       /Users/username/project
     ```
   - A path that leaves the allowed directories, directly or through a symlink, is refused with `Access denied - path outside allowed directories: <path> not in <directories>`. The message names the path as it was requested, never a symlink's target. A dangling symlink whose target is inside the allowed directories is reported as `Broken symlink: <path> points to a target that does not exist`
   - Server requires at least ONE allowed directory to operate
   - A path is checked and then used, so on macOS and Linux each write, each read of a file's content or metadata, 