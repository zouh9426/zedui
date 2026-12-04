"""Stage and replace legacy bridge files without clobbering the design source."""

import os
import shutil
import stat
import tempfile


def same_output_file(left, right):
    """Compare normalized destinations and existing filesystem identities."""
    if os.path.normcase(os.path.realpath(left)) == os.path.normcase(os.path.realpath(right)):
        return True
    try:
        return os.path.samefile(left, right)
    except (FileNotFoundError, NotADirectoryError):
        return False


def _fingerprint(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def output_state(path):
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode)):
        raise ValueError("output must be a file: %s" % path)
    target = None
    if stat.S_ISLNK(info.st_mode):
        try:
            target = _fingerprint(os.stat(path))
        except FileNotFoundError:
            pass  # Preserve the identity of a dangling link as well.
    return _fingerprint(info), target


def _make_parent_dirs(directory, created):
    missing = []
    while not os.path.isdir(directory):
        parent = os.path.dirname(directory)
        if parent == directory or os.path.lexists(directory):
            raise ValueError("output parent is not a directory: %s" % directory)
        missing.append(directory)
        directory = parent
    for directory in reversed(missing):
        try:
            os.mkdir(directory)
        except FileExistsError:
            if not os.path.isdir(directory):
                raise
        else:
            created.append(directory)


def _matches_replacement(current, staged):
    # A successful rename may change ctime while leaving the staged identity
    # and content metadata intact.
    return current is not None and current[0][:-1] == staged[0][:-1] and current[1] == staged[1]


def _verify_outputs(expected):
    for path, state in expected.items():
        if output_state(path) != state:
            raise ValueError("output changed during synchronization: %s" % path)


def write_outputs(design_path, design_content, design_state, css_path=None, css_content=None):
    """Stage both outputs, then install CSS before updating the canonical document.

    Roll back an installed output if a later replacement fails. A backup is
    retained with its path in the error if it cannot safely be restored.
    """
    if css_path is not None:
        if same_output_file(design_path, css_path):
            raise ValueError("DESIGN.md and --tokens-css must refer to different files")
        design = os.path.normcase(os.path.realpath(design_path))
        css = os.path.normcase(os.path.realpath(css_path))
        if design.startswith(css + os.sep) or css.startswith(design + os.sep):
            raise ValueError("neither bridge output may be a parent directory of the other")
    expected = {design_path: design_state}
    updates = {}
    if css_path is not None:
        expected[css_path] = output_state(css_path)
        updates[css_path] = css_content
    if design_content is not None:
        updates[design_path] = design_content

    staged = []
    attempted = []
    keep = set()
    created = []
    complete = False
    try:
        for path, content in updates.items():
            parent = os.path.dirname(os.path.abspath(path))
            _make_parent_dirs(parent, created)
            folder = tempfile.mkdtemp(dir=parent, prefix=".zedui-", suffix=".tmp")
            replacement = os.path.join(folder, "replacement")
            backup = os.path.join(folder, "original") if expected[path] is not None else None
            staged.append((path, folder, replacement, backup))
            if backup is not None:
                shutil.copy2(path, backup, follow_symlinks=False)
            descriptor = os.open(replacement, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as fh:
                fh.write(content)
            mode = expected[path][0][2] if expected[path] is not None else None
            if mode is not None and stat.S_ISREG(mode):
                os.chmod(replacement, stat.S_IMODE(mode))

        for path, folder, replacement, backup in staged:
            _verify_outputs(expected)
            replacement_state = output_state(replacement)
            attempted.append((path, folder, backup, replacement_state, expected[path]))
            os.replace(replacement, path)
            current = output_state(path)
            if not _matches_replacement(current, replacement_state):
                raise ValueError("output changed immediately after replacement: %s" % path)
            expected[path] = current
        _verify_outputs(expected)
        complete = True
    except (OSError, ValueError, KeyboardInterrupt) as error:
        failures = []
        for path, folder, backup, replacement_state, original_state in reversed(attempted):
            try:
                current = output_state(path)
                if current == original_state:
                    continue
                if not _matches_replacement(current, replacement_state):
                    raise ValueError("output changed after replacement")
                if backup is None:
                    os.unlink(path)
                else:
                    os.replace(backup, path)
            except (OSError, ValueError) as rollback_error:
                if backup is not None:
                    keep.add(folder)
                failures.append("%s: %s%s" % (
                    path, rollback_error, " (backup: %s)" % backup if backup is not None else ""))
        if failures:
            raise ValueError("%s; could not restore %s" % (error, "; ".join(failures))) from error
        raise
    finally:
        for _, folder, _, _ in staged:
            if folder not in keep:
                shutil.rmtree(folder)
        if not complete:
            for directory in reversed(created):
                try:
                    os.rmdir(directory)
                except OSError:
                    # A concurrently added file or a retained backup owns the directory.
                    pass
