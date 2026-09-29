# Recora storage retention (Step 6.3)

Recora v1 never automatically deletes accepted original lecture media or a
`full_archive.zip`. A path is eligible for automatic cleanup only when its exact
role is known to be temporary. Being under `generated/` is not sufficient.

| Class | Paths and meaning | Automatic cleanup |
| --- | --- | --- |
| Protected | `lectures/<id>/original/audio/`, `original/images/`, `session.json`, completed `generated/manifests/<snapshot>/`, completed `generated/results/<id>/results.json`, and every `full_archive.zip` | Never |
| Regenerable | `processed/<run>/normalized.m4a`, completed segmentation/export runs under `generated/<run>/`, completed ChatGPT package copies, and part ZIPs | Never by default |
| Temporary | Interrupted `uploads/<id>/` staging, explicitly named `*.pending.*` files, and `pending_<id>` or `packages_pending_<id>` publication directories | Only when old and inactive |

A completed `generated/archives/<run>/` contains part ZIPs alongside the
protected `full_archive.zip`. Cleanup never selects that run directory or its
completed part ZIPs. Even an unpublished `generated/archives/pending_<id>/`
directory is retained if it contains a `full_archive.zip`. This also preserves
the required parent structure. Unknown files, names, and directories are
retained.

## Automatic cleanup

The default `temporary_retention_days` is **30** (configurable from 1 to 3650
in `config.local.json`). On startup, after interrupted jobs and uploads are
reconciled but before requests are served, Recora removes only recognized
temporary paths older than the cutoff. It uses the newest modification time
within a candidate tree. For upload sessions it also uses the persisted last
chunk activity time; rewriting upload metadata during restart does not reset
that activity clock.

An upload with status `receiving` remains active even between chunk requests.
Only `interrupted` uploads with no published lecture can age out. A lecture in
a transient processing state is skipped. Manual cleanup execution is refused
while the normal Windows Recora runner holds its data-root instance guard. The
scanner rejects links and junctions and never follows them. An unsafe or
unrecognized tree is retained. Cleanup events record category and lecture ID,
not filenames or private absolute paths.

## Review before removing

From the repository root, a dry run lists eligible relative paths without
deleting anything:

```powershell
.\.venv\Scripts\python.exe -m app.storage_cleanup
```

When Recora is stopped, explicitly remove eligible temporary items:

```powershell
.\.venv\Scripts\python.exe -m app.storage_cleanup --execute
```

There is no v1 UI control to delete regenerable output. A future manual
rebuild/removal action would need to distinguish part ZIPs from protected full
archives within the same run.
