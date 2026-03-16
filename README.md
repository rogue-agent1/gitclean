# gitclean

Git repository cleanup and analysis tool. Zero dependencies.

## Commands

```bash
gitclean branches              # List merged branches safe to delete
gitclean branches --delete     # Delete them
gitclean large [-n 20]         # Find largest files in history
gitclean stats                 # Repository statistics
gitclean gc                    # Aggressive garbage collection
```

## Requirements

- Python 3.6+ (stdlib only)
- Must be run inside a git repository
