# mcp-server-git: A git MCP server

<!-- mcp-name: io.github.modelcontextprotocol/server-git -->

## Overview

A Model Context Protocol server for Git repository interaction and automation. This server provides tools to read, search, and manipulate Git repositories via Large Language Models.

Source: https://github.com/modelcontextprotocol/servers/tree/main/src/git

Requires MCP Python SDK 2.x (`mcp>=2.3,<3`). The server is built on the SDK's high-level `MCPServer`: each tool is a typed Python function, and the SDK derives its input schema from the signature.

Please note that mcp-server-git is currently in early development. The functionality and available tools are subject to change and expansion as we continue to develop and improve the server.

### Tools

Every tool's `repo_path` is taken literally: neither a leading `~` nor `$NAME` or `${NAME}` is expanded, and a relative path is relative to the server's working directory.

1. `git_status`
   - Shows the working tree status
   - Input:
     - `repo_path` (string): Path to Git repository
   - Returns: Current status of working directory as text output

2. `git_diff_unstaged`
   - Shows changes in working directory not yet staged
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `context_lines` (number, optional): Number of context lines to show, at least 0 (default: 3)
   - Returns: Diff output of unstaged changes

3. `git_diff_staged`
   - Shows changes that are staged for commit
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `context_lines` (number, optional): Number of context lines to show, at least 0 (default: 3)
   - Returns: Diff output of staged changes

4. `git_diff`
   - Shows differences between branches or commits, or across a revision range
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `target` (string): Target branch or commit to compare with, or a revision range: `a..b` (from `a` to `b`) or `a...b` (from the merge base of `a` and `b` to `b`). An omitted endpoint means `HEAD`; each endpoint must resolve and cannot start with `-`
     - `context_lines` (number, optional): Number of context lines to show, at least 0 (default: 3)
   - Returns: Diff output comparing the working tree with target, or the two endpoints of a range with each other

5. `git_diff_summary`
   - Lists the changed files with their added and deleted line counts, and none of their content: which files changed, and by how much, without the patch
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `scope` (string): What to summarize: `unstaged` (the changes `git_diff_unstaged` shows), `staged` (those `git_diff_staged` shows) or `revision` (those `git_diff` shows for `target`)
     - `target` (string, optional): The revision or revision range to compare with, as for `git_diff`. Required with scope `revision`; an error with any other scope, rather than ignored
   - Returns: Structured content that follows the tool's `outputSchema`, with the same JSON in the text block:

     ```json
     {
       "files": [
         { "path": "src/example.py", "added": 4, "deleted": 2 },
         { "path": "image.bin", "added": null, "deleted": null },
         { "path": "new-name.txt", "added": 0, "deleted": 0, "old_path": "old-name.txt" }
       ]
     }
     ```

   - The counts are those of `git diff --numstat`. They are `null` for a binary file, and `old_path` is present only for a file Git reports as renamed or copied. Every changed file is listed, with no filtering or truncation; `files` is empty when nothing changed. As in the other diff tools, untracked files are not included and a submodule is one entry, for its commit
   - A path is given as it is, relative to the repository root, with no quoting, so it can contain a tab or a newline. Each byte sequence in it that is not valid UTF-8 is shown as U+FFFD (`�`), as in the other tools' output, so such a path cannot be passed back to `git_add`
   - While a merge has conflicts, a conflicted file is listed with counts of 0 (Git marks it as unmerged), and with scope `unstaged` it is listed a second time with the counts of its working-tree content against the current branch's version

6. `git_commit`
   - Records changes to the repository
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `message` (string): Commit message
   - Returns: Confirmation with new commit hash; an error if nothing is staged (as `git commit` without `--allow-empty`), except while a merge is in progress (`MERGE_HEAD` present), where git also allows an empty commit. While a merge is in progress the commit concludes it: its parents are `HEAD` and every `MERGE_HEAD` commit, and the merge state is cleared
   - Refuses to conclude a merge that has an autostash (`.git/MERGE_AUTOSTASH`, left by `git merge --autostash`), and changes nothing: it does not reapply the stashed changes, so conclude that merge with `git commit`, which does

7. `git_add`
   - Adds file contents to the staging area
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `files` (string[]): Non-empty array of file paths to stage; `["."]` stages everything
   - Returns: Confirmation of staged files, or a message saying nothing was staged when the call left the index unchanged

8. `git_reset`
   - Unstages all staged changes
   - Input:
     - `repo_path` (string): Path to Git repository
   - Returns: Confirmation of reset operation

9. `git_log`
   - Shows the commit log, newest commit first. With only `repo_path` it returns the latest commits; the two timestamps are optional filters for a date range
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `max_count` (number, optional): Maximum number of commits to show, at least 1 (default: 10)
     - `start_timestamp` (string, optional): Only show commits at or after this time; omit for no lower bound. Accepts ISO 8601 format (e.g., '2024-01-15T14:30:25'), relative dates (e.g., '2 weeks ago', 'yesterday'), or absolute dates (e.g., '2024-01-15', 'Jan 15 2024')
     - `end_timestamp` (string, optional): Only show commits at or before this time; omit for no upper bound. Accepts ISO 8601 format (e.g., '2024-01-15T14:30:25'), relative dates (e.g., '2 weeks ago', 'yesterday'), or absolute dates (e.g., '2024-01-15', 'Jan 15 2024')
   - Returns: `Commit history:` followed by one entry per commit (hash, author, date and message), newest first. When a timestamp filter matches no commits, the text says so and suggests omitting both timestamps, rather than returning an empty history

10. `git_create_branch`
    - Creates a new branch
    - Inputs:
      - `repo_path` (string): Path to Git repository
      - `branch_name` (string): Name of the new branch
      - `base_branch` (string, optional): Branch, tag or commit SHA to create from (defaults to the current branch, or to the current commit when HEAD is detached)
    - Returns: Confirmation of branch creation, naming the base branch, or the short SHA when the base is a commit
11. `git_checkout`
   - Switches branches
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `branch_name` (string): Name of branch to checkout
   - Returns: Confirmation of branch switch, or `HEAD is now detached at <short sha>` when `branch_name` is not a branch (a sha, tag or other revision)
   - Behaves as `git checkout` does: it overwrites an ignored file the target tracks, and a target that has a file where a checked-out submodule is deletes the submodule's directory, with any edited, untracked or ignored files in it. A path Git refuses to write is reported as Git's error, with nothing changed
12. `git_merge`
   - Merges a branch into the current branch, or changes nothing
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `source_branch` (string): Branch, tag or commit to merge into the current branch (check out the branch to merge into first with `git_checkout`)
     - `fast_forward_only` (boolean, optional): Only fast-forward, failing if the branches have diverged (default `true`). `false` lets Git create a merge commit when they have
   - Returns: `Fast-forwarded`, `Merged ... with merge commit <short sha>`, or `Already up to date`
   - Refuses a detached HEAD, a working tree with uncommitted changes and a merge already in progress. A merge that stops on conflicts is aborted (`git merge --abort`) and the error names the conflicting files, so HEAD and the tracked files are left as they were (as with `git merge --abort`, an ignored file the merge overwrote before stopping, or a replaced submodule's files, are not restored); a merge Git refuses outright (an untracked file in the way, a path Git refuses to write) is reported as Git's error, with nothing changed
   - Otherwise behaves as `git merge` does. A fast-forward does not overwrite an ignored local file the source tracks (`--no-overwrite-ignore`), but a merge commit does, as Git does; and a source that has a file where a checked-out submodule is deletes the submodule's directory, with any edited, untracked or ignored files in it. Move such files, or save that work and run `git submodule deinit <path>`, first
13. `git_show`
   - Shows the contents of a commit, or of a file or directory at a revision
   - Inputs:
     - `repo_path` (string): Path to Git repository
     - `revision` (string): The revision (commit hash, branch name, tag) or object spec (`HEAD:path/to/file`) to show. A path is read as `git show` reads it: a directory may end in `/`, as the tool's own directory listing prints it (`HEAD:src/`), and a path starting with `./` is taken from the repository root (`HEAD:./`, `HEAD:./README.md`)
   - Returns: Contents of the specified commit, file content, or directory listing

14. `git_branch`
   - List Git branches
   - Inputs:
     - `repo_path` (string): Path to the Git repository.
     - `branch_type` (string): Whether to list local branches ('local'), remote branches ('remote') or all branches('all').
     - `contains` (string, optional): The commit sha that branch should contain. Do not pass anything to this param if no commit sha is specified
     - `not_contains` (string, optional): The commit sha that branch should NOT contain. Do not pass anything to this param if no commit sha is specified
   - Returns: One branch name per line, with none of `git branch`'s markers, colors or detached-HEAD entry, so each can be passed as is to `git_checkout`, `git_diff`, `git_show` or `git_merge`. Local branches are bare (`main`); remote ones are `origin/main` for 'remote' and `remotes/origin/main` for 'all'. A remote's default-branch pointer is listed as `origin/HEAD`

15. `git_remote`
   - Lists the repository's remotes with their fetch and push URLs, like `git remote -v`
   - Inputs:
     - `repo_path` (string): Path to the Git repository.
   - Returns: One line per remote and direction, `<name>\t<url> (fetch)` or `(push)` (a partial clone's fetch line ends with its filter, such as ` [blob:none]`), or `No remotes configured`
   - A credential embedded in a URL is never returned: the whole userinfo of a URL such as `https://user:token@host/...` or `https://token@host/...` is shown as `<redacted>`, and so is every query value (`?private_token=<redacted>`, keeping the parameter names) and a non-empty fragment (`#<redacted>`). An SSH username (`ssh://git@host/...`) is kept, since it names an account rather than authenticating one; a password after it is redacted. A remote-helper address (`https::https://user:token@host/...`) has its inner URL redacted the same way; an address after `<transport>::` that is not a URL, such as the command line of an `ext::` remote, is shown as `<transport>::<redacted>`. A scheme-relative address (`//user:token@host/...`) is redacted like a URL: its userinfo, query values and fragment are shown as `<redacted>`, and it is shown as `//<redacted>` when a `?` or `#` comes before the userinfo's `@`. A URL where a `?` or `#` comes befo