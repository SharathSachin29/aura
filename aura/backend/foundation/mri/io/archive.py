"""Safe ZIP archive inspection and extraction helpers (zip-slip and zip-bomb guards)."""
from __future__ import annotations

import shutil
import stat
from pathlib import Path
import zipfile

DEFAULT_MAX_FILES = 2048
DEFAULT_MAX_TOTAL_BYTES = 512 * 1024 * 1024  # 512 MiB
_CHUNK_SIZE = 1 << 20


class UnsafeArchiveError(ValueError):
    """Raised when a ZIP archive violates traversal, symlink, or size bounds."""


def _validated_target(root: Path, member: zipfile.ZipInfo) -> Path:
    mode = (member.external_attr >> 16) & 0xFFFF
    if stat.S_ISLNK(mode):
        raise UnsafeArchiveError(f"Refusing symlink archive entry: {member.filename}")
    normalized = Path(member.filename.replace("\\", "/"))
    if normalized.is_absolute() or any(part == ".." for part in normalized.parts):
        raise UnsafeArchiveError(f"Unsafe archive path traversal entry: {member.filename}")
    dest = (root / normalized).resolve()
    root_resolved = root.resolve()
    if dest != root_resolved and not dest.is_relative_to(root_resolved):
        raise UnsafeArchiveError(f"Archive entry escapes destination: {member.filename}")
    return dest


def inspect_zip_entries(
    zip_path: Path,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
) -> list[zipfile.ZipInfo]:
    """Validate entry headers of ``zip_path`` without extracting payload bytes."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) > max_files:
            raise UnsafeArchiveError(
                f"Archive exceeds maximum entry count ({len(infos)} > {max_files})"
            )
        declared_total = 0
        for info in infos:
            if info.file_size < 0:
                raise UnsafeArchiveError(f"Invalid member size in archive: {info.filename}")
            declared_total += info.file_size
            if declared_total > max_total_bytes:
                raise UnsafeArchiveError(
                    f"Archive uncompressed size exceeds limit ({max_total_bytes} bytes)"
                )
        return infos


def safe_extract_zip(
    zip_path: Path,
    dest_dir: Path,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
) -> list[Path]:
    """Extract ``zip_path`` into ``dest_dir`` enforcing traversal and size limits."""
    root = Path(dest_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    extracted: list[Path] = []
    running_bytes = 0
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) > max_files:
            raise UnsafeArchiveError(
                f"Archive exceeds maximum entry count ({len(infos)} > {max_files})"
            )
        for info in infos:
            if info.file_size < 0 or info.file_size > max_total_bytes:
                raise UnsafeArchiveError(f"Archive entry exceeds size limit: {info.filename}")
            target = _validated_target(root, info)
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info, "r") as src, target.open("wb") as dst:
                while True:
                    chunk = src.read(_CHUNK_SIZE)
                    if not chunk:
                        break
                    running_bytes += len(chunk)
                    if running_bytes > max_total_bytes:
                        raise UnsafeArchiveError(
                            f"Archive decompressed size exceeds limit ({max_total_bytes} bytes)"
                        )
                    dst.write(chunk)
            extracted.append(target)
    return extracted


def safe_extract_first_file(
    zip_path: Path,
    dest_dir: Path,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_member_bytes: int = 256 * 1024 * 1024,
) -> Path | None:
    """Safely extract the first regular non-macOS-metadata member for routing detection."""
    root = Path(dest_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        if len(infos) > max_files:
            raise UnsafeArchiveError(
                f"Archive exceeds maximum entry count ({len(infos)} > {max_files})"
            )
        for info in infos:
            if info.is_dir() or info.filename.startswith("__MACOSX"):
                continue
            if info.file_size < 0 or info.file_size > max_member_bytes:
                raise UnsafeArchiveError(f"Archive entry exceeds size limit: {info.filename}")
            target = _validated_target(root, info)
            target.parent.mkdir(parents=True, exist_ok=True)
            written = 0
            with zf.open(info, "r") as src, target.open("wb") as dst:
                while True:
                    chunk = src.read(_CHUNK_SIZE)
                    if not chunk:
                        break
                    written += len(chunk)
                    if written > max_member_bytes:
                        raise UnsafeArchiveError(
                            f"Archive entry exceeds size limit ({max_member_bytes} bytes)"
                        )
                    dst.write(chunk)
            return target
    return None
