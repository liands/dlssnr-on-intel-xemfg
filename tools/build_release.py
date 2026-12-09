"""Build a clean binary release with portable paths; requires the complete runtime tree."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    config = json.loads((ROOT / 'project.json').read_text(encoding='utf-8-sig'))
    assert not Path(config['active_nr_path']).is_absolute(), 'Configuration must use relative paths'
    for required in ('nr-0.0.8/python/python.exe', 'nr-0.0.8/NR-Setup.exe', 'overrides/OptiScaler.dll',
                     'dlss-unlocked/OptiScaler/libxess.dll', 'sources/OptiScaler-v0.10.6-corresponding-source.zip'):
        assert (ROOT / required).is_file(), 'Missing Release asset: ' + required
    for state in ('backups', 'components', 'integrations', 'component-transactions', 'integration-state.json',
                  'nr-0.0.8/work/windows-profile.json', 'nr-0.0.8/work/windows-games.json',
                  'nr-0.0.8/work/nr_settings.json', 'nr-0.0.8/work/nr_trigger', 'nr-0.0.8/work/mlxw'):
        assert not (ROOT / state).exists(), 'Use a clean distribution tree; found local state: ' + state
    files = []
    for path in sorted(ROOT.rglob('*')):
        rel = path.relative_to(ROOT)
        if not path.is_file() or rel.parts[0] in ('dist', '.git') or '__pycache__' in rel.parts:
            continue
        if path.suffix.lower() in ('.pyc', '.log'):
            continue
        assert path.suffix.lower() != '.safetensors', 'Do not publish model weights'
        assert not (path.suffix.lower() == '.dll' and path.name.lower().startswith('nvngx_')), 'Do not publish NVIDIA model DLLs'
        # UI preferences are regenerated, but a deliberately clean update_check=false file can ship.
        if rel.parts[:3] == ('nr-0.0.8', 'work', 'windows-wizard') and path.name != 'ui.json':
            continue
        files.append(path)
    immutable = [p for p in files if p.name != 'SHA256SUMS.txt' and
                 p.relative_to(ROOT).parts[:3] != ('nr-0.0.8', 'work', 'windows-wizard')]
    sums = ROOT / 'SHA256SUMS.txt'
    sums.write_text(''.join(digest(p) + '  ' + p.relative_to(ROOT).as_posix() + '\n' for p in immutable), encoding='utf-8')
    if sums not in files:
        files.append(sums)
    DIST.mkdir(exist_ok=True)
    version = json.loads((ROOT / 'release.json').read_text(encoding='utf-8-sig'))['version']
    target = DIST / ('DLSS-NR-on-Intel-XeMFG-' + version + '-Windows-x64.zip')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        for path in files:
            archive.write(path, 'DLSS NR on Intel + XeMFG/' + path.relative_to(ROOT).as_posix(),
                          compress_type=zipfile.ZIP_STORED if path.suffix.lower() == '.zip' else zipfile.ZIP_DEFLATED)
    target.with_suffix('.zip.sha256').write_text(digest(target) + '  ' + target.name + '\n', encoding='utf-8')
    print(json.dumps({'file': str(target), 'bytes': target.stat().st_size, 'files': len(files), 'sha256': digest(target)}))

if __name__ == '__main__':
    main()
