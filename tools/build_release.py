"""Build a clean, portable public release from the complete runtime tree."""
from pathlib import Path,PurePosixPath
import hashlib,json,re,zipfile

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
PRIVATE_ROOTS={'backups','components','integrations','component-transactions'}
PRIVATE_FILES={'integration-state.json','nr-0.0.9.5/work/windows-profile.json',
               'nr-0.0.9.5/work/windows-games.json','nr-0.0.9.5/work/nr_settings.json','nr-0.0.9.5/work/nr_trigger'}


def digest(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def company(data):
    key='CompanyName\0'.encode('utf-16le');offset=data.find(key)
    if offset<0:return ''
    offset+=len(key)
    while data[offset:offset+2]==b'\0\0':offset+=2
    end=offset
    while end+2<=len(data) and data[end:end+2]!=b'\0\0':end+=2
    return data[offset:end].decode('utf-16le',errors='replace')


def forbidden(name,data=None):
    name=PurePosixPath(name.replace('\\','/')).name.lower()
    if name.endswith(('.safetensors','.onnx','.ckpt')):return True
    if name.endswith('.dll'):
        if re.fullmatch(r'(?:nvngx_.*|nvapi(?:64)?|nvcuda|nvml|sl\..*)\.dll',name):return True
        if data is not None and 'nvidia' in company(data).casefold():return True
    return False


def scan_source_archive(path):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None,'Invalid source archive: '+str(path)
        for item in archive.infolist():
            name=PurePosixPath(item.filename)
            assert not name.is_absolute() and '..' not in name.parts,item.filename
            assert '.git' not in name.parts,item.filename
            assert name.name not in ('windows-profile.json','windows-games.json','nr_settings.json'),item.filename
            data=archive.read(item) if item.filename.lower().endswith('.dll') else None
            assert not forbidden(item.filename,data),'Forbidden source member: '+item.filename


def main():
    config=json.loads((ROOT/'project.json').read_text(encoding='utf-8-sig'))
    assert not Path(config['active_nr_path']).is_absolute() and not Path(config['dlss_unlocked_path']).is_absolute()
    assert not config.get('target_game'),'Do not publish a personal game selection'
    metadata=json.loads((ROOT/'overrides/native-build.json').read_text())
    source=Path(metadata['corresponding_source'])
    assert not source.is_absolute() and (ROOT/source).resolve().is_relative_to(ROOT)
    for relative in ('nr-0.0.9.5/python/python.exe','nr-0.0.9.5/NR-Setup.exe','overrides/OptiScaler.dll',
                     'dlss-unlocked/OptiScaler/amd_fidelityfx_dx12.dll',str(source)):
        assert (ROOT/relative).is_file(),'Missing binary/source: '+relative
    assert digest(ROOT/'overrides/OptiScaler.dll')==metadata['sha256']
    assert digest(ROOT/source)==metadata['corresponding_source_sha256']
    for name,expected in metadata['companion_sha256'].items():
        assert digest(ROOT/'dlss-unlocked/OptiScaler'/name)==expected,name
    for relative in PRIVATE_ROOTS|PRIVATE_FILES|{'nr-0.0.9.5/work/mlxw'}:
        assert not (ROOT/relative).exists(),'Private runtime state: '+relative
    files=[]
    for path in sorted(ROOT.rglob('*')):
        rel=path.relative_to(ROOT)
        if not path.is_file() or rel.parts[0] in ('dist','.git') or '__pycache__' in rel.parts:continue
        assert not path.is_symlink() and not getattr(path,'is_junction',lambda:False)(),str(path)
        if path.suffix.lower() in ('.pyc','.log'):continue
        if rel.parts[:3]==('nr-0.0.9.5','work','windows-wizard') and path.name!='ui.json':continue
        assert not path.name.startswith(('DLSS-NR-report','nr_settings.json')),'Private report/settings'
        data=path.read_bytes() if path.suffix.lower()=='.dll' else None
        assert not forbidden(rel.as_posix(),data),'NVIDIA binary/model: '+str(rel)
        if path.suffix.lower()=='.zip':scan_source_archive(path)
        files.append(path)
    immutable=[p for p in files if p.name!='SHA256SUMS.txt' and p.relative_to(ROOT).parts[:3]!=('nr-0.0.9.5','work','windows-wizard')]
    sums=ROOT/'SHA256SUMS.txt'
    sums.write_text(''.join(digest(p)+'  '+p.relative_to(ROOT).as_posix()+'\n' for p in immutable),encoding='utf-8')
    if sums not in files:files.append(sums)
    DIST.mkdir(exist_ok=True)
    release=json.loads((ROOT/'release.json').read_text());version=release['version']
    assert release['nvidia_binaries_included'] is False and release['model_weights_included'] is False
    target=DIST/f'DLSS-NR-on-Intel-XeMFG-{version}-Windows-x64.zip'
    assert not target.exists(),'Refuse overwrite of an existing versioned release'
    with zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
        for path in files:
            archive.write(path,'DLSS NR on Intel + XeMFG/'+path.relative_to(ROOT).as_posix(),
                compress_type=zipfile.ZIP_STORED if path.suffix.lower()=='.zip' else zipfile.ZIP_DEFLATED)
    checksum=digest(target)
    target.with_suffix('.zip.sha256').write_text(checksum+'  '+target.name+'\n',encoding='utf-8')
    print(json.dumps({'file':str(target),'version':version,'bytes':target.stat().st_size,'files':len(files),'sha256':checksum}))


if __name__=='__main__':main()
