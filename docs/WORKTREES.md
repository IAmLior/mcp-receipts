# Git Worktrees in This Project

This project uses **Git worktrees** to maintain multiple branches simultaneously in separate directories. This approach allows easy navigation between different development stages without switching branches.

## Worktree Structure

Each step in the project development is maintained as a separate worktree:

```
<path>/mcp-receipts                  182ee69 [master]
<path>/mcp-receipts/worktrees/step1  7c68afe [step1]
<path>/mcp-receipts/worktrees/step2  f3ca56f [step2]
<path>/mcp-receipts/worktrees/step3  5f1e39f [step3]
<path>/mcp-receipts/worktrees/step4  e33090a [step4]
<path>/mcp-receipts/worktrees/step5  182ee69 [step5]
```

## Branch History

The project evolved through five distinct steps, each building on the previous:

```
* 182ee69 (HEAD -> master, step5) step 5: add SDK, CLI & Web UI & pack as a python package
* e33090a (step4) step 4: Transport layer (http)
* 5f1e39f (step3) step3: add MCP resources and prompts primitives
*   f128bf4 Merge branch 'step2'
|\
| * f3ca56f (step2) Update .gitignore with explicit Python cache patterns
| * 4339ed6 Step 2: Add MCP server with Tools layer
* | 7c68afe (step1) Remove cached files that should be ignored (__pycache__, .db)
|/
* 53774cf Step 1: Core backend foundation with SQLite - Domain models, Repository pattern, Business logic, 51 passing tests
* 159360c ignore worktrees folder
```

## Development Steps

- **Step 1**: Core backend foundation with SQLite (Domain models, Repository pattern, Business logic)
- **Step 2**: MCP server with Tools layer
- **Step 3**: MCP resources and prompts primitives
- **Step 4**: Transport layer (HTTP)
- **Step 5**: SDK, CLI & Web UI + Python package

## Working with Worktrees

### List all worktrees
```bash
git worktree list
```

### Add a new worktree
```bash
git worktree add worktrees/<branch-name> <branch-name>
```

### Remove a worktree
```bash
git worktree remove worktrees/<branch-name>
```

### Navigate to a specific step
```bash
cd worktrees/step1  # or step2, step3, etc.
```

## Benefits

- **No branch switching**: Each step exists in its own directory
- **Easy comparison**: Compare implementations across steps side-by-side
- **Parallel work**: Run tests or servers from different steps simultaneously
- **Educational clarity**: Clear separation of development stages
