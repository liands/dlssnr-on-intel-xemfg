"""Verify immutable files of an extracted Release, without writing to a game."""
from pathlib import Path
import hashlib

root = Path(__file__).resolve().parents[1]
failed = []
for line in (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    expected, name = line.split('  ', 1)
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        failed.append(name)
        continue
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != expected:
        failed.append(name)
print('Integridade OK.' if not failed else 'Arquivos ausentes ou alterados:\n' + '\n'.join(failed))
raise SystemExit(bool(failed))
