# Removed init files

This document records the initialization files that were removed during the repo cleanup.

Removed files:

- `js/init_new.js` — Deprecated placeholder and empty; removed from repository.
- `js/init.js.tmp` — Deprecated placeholder and empty; removed from repository.
- `js/init.js` — Replaced by `js/init-compat.js` and removed from repository.

If you still need to remove these files from Git history or want to commit the removal locally, run:

```powershell
# From project root
git rm js/init_new.js js/init.js.tmp js/init.js
git commit -m "chore(cleanup): remove deprecated init files"
```

The files are now deleted from the workspace and codebase; keep `js/init-compat.js` for compatibility if needed.
