"""NR Intel 0.0.8 + OptiScaler XeMFG: reversible, project-local integration.

Run with the copied NR Python: python -B unified_setup.py preflight|install|status|restore.
No downloads, registry changes, NVIDIA NR runtime or game launcher changes.
"""
from __future__ import annotations
import argparse
import configparser
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import time

LEGACY_COMPANIONS = ('libxess.dll', 'libxess_fg.dll', 'libxell.dll', 'D3D12Core.dll')
COMPANIONS = (*LEGACY_COMPANIONS, 'amd_fidelityfx_dx12.dll')
GAME_SCOPE = ('dlss-nr', 'OptiScaler', 'dxgi.dll', 'OptiScaler.ini',
              'amd_fidelityfx_dx12.dll', 'amd_fidelityfx_dx12_nr_orig.dll',
              'nr-xess.txt', 'nr-xess.log')
WORK_SCOPE = ('windows-profile.json', 'nr_settings.json', 'nr_trigger')

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def atomic_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.new')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(temporary, path)

def no_links(path, *, recursive=True):
    path = Path(path)
    for p in (path, *path.parents):
        if p.is_symlink() or getattr(p, 'is_junction', lambda: False)():
            raise ValueError(f'Link/junction not allowed: {p}')
    if recursive and path.is_dir():
        for root, dirs, files in os.walk(path, followlinks=False):
            for name in dirs + files:
                p = Path(root) / name
                if p.is_symlink() or getattr(p, 'is_junction', lambda: False)():
                    raise ValueError(f'Link/junction not allowed: {p}')

def file_map(path):
    path = Path(path)
    if not path.exists():
        return None
    no_links(path)
    if path.is_file():
        return {'kind': 'file', 'sha256': sha(path)}
    return {'kind': 'directory', 'files': {str(p.relative_to(path)): sha(p)
            for p in sorted(path.rglob('*')) if p.is_file()}}

def copy_path(source, target):
    source, target = Path(source), Path(target)
    no_links(source)
    no_links(target.parent)
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_dir():
        shutil.copytree(source, target)
    else:
        shutil.copy2(source, target)
    if file_map(source) != file_map(target):
        raise ValueError(f'Backup/copy verification failed: {target}')

def optiscaler_payload(root, package):
    payload = Path(root) / 'overrides' / 'OptiScaler.dll'
    manifest = Path(root) / 'overrides' / 'native-build.json'
    if not payload.exists() and not manifest.exists():
        return Path(package) / 'dxgi.dll'
    no_links(payload)
    no_links(manifest)
    if not payload.is_file() or not manifest.is_file():
        raise ValueError('Incomplete native OptiScaler overlay')
    metadata = json.loads(manifest.read_text(encoding='utf-8'))
    if sha(payload) != metadata.get('sha256'):
        raise ValueError('Native OptiScaler overlay hash verification failed')
    return payload

def companion_payloads(root, package):
    """Validate source companions; installed ownership is recorded separately per game."""
    manifest = Path(root) / 'overrides' / 'native-build.json'
    expected = {}
    if manifest.is_file():
        no_links(manifest, recursive=False)
        expected = json.loads(manifest.read_text(encoding='utf-8')).get('companion_sha256', {})
        if expected and (not isinstance(expected, dict) or set(expected) != set(COMPANIONS)):
            raise ValueError('Incomplete FG companion integrity manifest')
    paths = []
    for name in COMPANIONS:
        path = Path(package) / 'OptiScaler' / name
        no_links(path, recursive=False)
        if not path.is_file():
            raise ValueError('Missing FG companion: ' + str(path))
        if expected and sha(path) != expected[name]:
            raise ValueError('FG companion hash verification failed: ' + name)
        paths.append(path)
    return tuple(paths)


def scoped_remove(root, name, allowed):
    root = Path(root).resolve()
    if name not in allowed or Path(name).name != name:
        raise ValueError('Deletion is outside the exact authorized scope')
    target = root / name
    no_links(target)
    if target.resolve().parent != root:
        raise ValueError('Resolved deletion target escaped its root')
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink(missing_ok=True)

def render_ini(template, multiplier, enabled=True):
    if type(multiplier) is not int or not 2 <= multiplier <= 6:
        raise ValueError('Multiplier must be between 2 and 6')
    replacements = {
        'Upscalers': {'Dx12Upscaler': 'xess'},
        'FrameGen': {'External': 'false', 'Enabled': 'true', 'FGInput': 'upscaler',
                     'FGOutput': 'xefg', 'FGNvngxReplacement': 'None'},
        'XeMFG': {'UnlockMFG': 'true', 'Source': 'OptiScaler',
                  'MaxInterpolatedFrames': str(multiplier - 1), 'ExtraPacing': 'false',
                  'ForceBorderless': 'true'},
        'XeFG': {'InterpolationCount': str(multiplier - 1)},
        'DLSSG': {'MfgUnlock': 'false', 'AdaMfgUnlock': 'false', 'AmpereMfgUnlock': 'false'},
        'SmoothMotion': {'Enabled': 'false'},
        'DlssNr': {'Enabled': 'false', 'UnlockGameNR': 'false', 'Preload': 'false'},
        'Inputs': {'EnableFfxInputs': 'true', 'UseFfxInputs': 'true'},
        'Libraries': {'OptiDllPath': 'OptiScaler', 'XeSSPath': 'OptiScaler'},
        'Menu': {'ShortcutKey': '0x23', 'IntelArcFgUi': 'true'},  # End; NR keeps Insert/Home.
        'Log': {'LogToFile': 'true'},
    }
    if type(enabled) is not bool:
        raise ValueError('FG enabled must be boolean')
    if not enabled:
        replacements['XeMFG']['UnlockMFG'] = 'false'
        replacements['FrameGen'].update(Enabled='false', FGInput='nofg', FGOutput='nofg')
    section = None
    seen = set()
    output = []
    def pending():
        if section in replacements:
            for key, value in replacements[section].items():
                if (section, key.casefold()) not in seen:
                    output.append(f'{key}={value}')
                    seen.add((section, key.casefold()))
    for line in template.splitlines():
        stripped = line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            pending()
            section = stripped[1:-1]
        elif section in replacements and stripped and stripped[0] not in ';#' and '=' in line:
            key = line.split('=', 1)[0].strip()
            match = next((k for k in replacements[section] if k.casefold() == key.casefold()), None)
            if match:
                if (section, match.casefold()) in seen:
                    continue
                line = f'{match}={replacements[section][match]}'
                seen.add((section, match.casefold()))
        output.append(line)
    pending()
    for name, values in replacements.items():
        if not any(s == name for s, _ in seen):
            output.extend(['', f'[{name}]', *[f'{k}={v}' for k, v in values.items()]])
    result = '\n'.join(output) + '\n'
    parsed = configparser.ConfigParser(interpolation=None, strict=False)
    parsed.read_string(result)
    for s, values in replacements.items():
        for k, v in values.items():
            if parsed[s][k] != v:
                raise ValueError(f'INI configuration mismatch: {s}/{k}')
    return result

class Integration:
    def __init__(self, root, core=None, profile=None):
        self.root = Path(root).resolve()
        self.config = json.loads((self.root / 'project.json').read_text(encoding='utf-8-sig'))
        # Distribution paths are relative to this application, never the shell's cwd.
        nr_path = Path(self.config['active_nr_path'])
        package_path = Path(self.config['dlss_unlocked_path'])
        self.nr = (nr_path if nr_path.is_absolute() else self.root / nr_path).resolve()
        self.package = (package_path if package_path.is_absolute() else self.root / package_path).resolve()
        selected_profile = profile
        target_game = self.config.get('target_game') or {}
        game_exe = profile.game_exe if profile is not None else target_game.get('executable')
        if not game_exe:
            raise ValueError('Selecione um jogo na aba Instalação antes de usar o XeMFG.')
        self.game_exe = Path(game_exe).resolve()
        self.game = self.game_exe.parent
        if self.game_exe.is_relative_to(self.root):
            raise ValueError('Select a game outside the NR application folder')
        for path in (self.root, self.nr, self.package, self.game):
            # Status polling must not walk every source/game file. Mutation helpers validate
            # their exact payload/subtree recursively before copying or removing it.
            no_links(path, recursive=False)
        if not self.nr.is_relative_to(self.root) or not self.package.is_relative_to(self.root):
            raise ValueError('NR and Frame Generation files must be inside the application folder')
        if (profile.api if profile is not None else target_game['api']) != 'd3d12':
            raise ValueError('This integration supports DirectX 12 only')
        self.state_path = self.root / 'integration-state.json'
        self.work_scope = WORK_SCOPE if selected_profile is None else ()
        self.restore_shared_work = selected_profile is None
        if selected_profile is not None:
            # One identity per game directory; launchers beside the rendering executable cannot
            # obtain a second backup that overwrites the first installation.
            key = hashlib.sha256(str(self.game).casefold().encode('utf-8')).hexdigest()[:24]
            legacy = self.read_state()
            if not legacy or Path(legacy['game']).parent.resolve() != self.game:
                self.state_path = self.root / 'integrations' / key / 'state.json'
                self.work_scope = ()  # Runtime knobs are shared by this NR application.
        if core is None:
            sys.path.insert(0, str(self.nr / 'scripts'))
            spec = importlib.util.spec_from_file_location('windows_wizard_core', self.nr / 'scripts/windows_wizard_core.py')
            core = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = core
            spec.loader.exec_module(core)
        self.core = core
        self.profile = core.Profile.from_dict(selected_profile.to_dict() if selected_profile is not None else json.loads((self.nr / 'work/windows-profile.json').read_text(encoding='utf-8-sig')))
        if self.profile.root.resolve() != self.nr or self.profile.game_exe.resolve() != self.game_exe:
            raise ValueError('NR profile does not match the development root and target game')
        self.profile.upscaler = 'xess'
        previous = self.read_state()
        if previous and Path(previous['game']).resolve() != self.game_exe:
            raise ValueError('This game directory is managed for another executable; select ' + previous['game'])

    def guard(self):
        ok, detail = self.core._install_process_guard(self.profile)
        if not ok:
            raise ValueError(detail)

    def preflight(self):
        self.guard()
        if self.core.pe_architecture(self.game_exe) != 'x64':
            raise ValueError('An x64 game is required')
        if self.core.anticheat(self.game_exe):
            raise ValueError('Automatic NR + XeMFG installation is unavailable for games with detected anti-cheat')
        required = {'ffxCreateContext', 'ffxDestroyContext', 'ffxConfigure', 'ffxQuery', 'ffxDispatch'}
        inputs = [p for p in self.core.ffx_libraries(self.game_exe)
                  if not p.is_relative_to(self.game / 'OptiScaler')
                  and required.issubset(set(self.core.pe_exports(p) or []))]
        if not inputs:
            raise ValueError('No compatible FidelityFX API input found. This first version requires a DX12 game with FSR 3.1 API; DX12 alone is insufficient.')
        optiscaler_payload(self.root, self.package)
        for p in (self.nr / 'nr_xess.dll', self.package / 'dxgi.dll',
                  *companion_payloads(self.root, self.package)):
            if not p.is_file() or self.core.pe_architecture(p) != 'x64':
                raise ValueError(f'Missing or non-x64 dependency: {p}')
        missing = set(self.core.pe_exports(self.package / 'OptiScaler/libxess.dll') or []) - set(self.core.pe_exports(self.nr / 'nr_xess.dll') or [])
        if missing:
            raise ValueError(f'NR lacks XeSS exports: {sorted(missing)}')
        if not self.core._weights_state(self.profile, self.profile.preset)['ready']:
            raise ValueError('The chosen NR preset must already be extracted; no downloads/extraction here')
        state = self.read_state()
        if state and state.get('status') in ('installed', 'installing', 'restore-failed'):
            raise ValueError('An integration is already installed or requires restoration')
        for name in ('OptiScaler', 'OptiScaler.ini', 'dxgi.dll'):
            if (self.game / name).exists():
                raise ValueError(f'Existing unrelated module must be handled separately: {self.game / name}')
        owns, detail = self.core._owned_installation(self.profile, adopt=True)
        if not owns:
            raise ValueError(detail)
        return {'ok': True, 'game': str(self.game_exe), 'nr_version': self.config['active_nr_version'],
                'xess_exports_compatible': True, 'game_running': False,
                'route': 'Game FidelityFX -> OptiScaler XeSS -> Intel NR -> XeFG',
                'compatibility': 'experimental', 'input_libraries': [str(p) for p in inputs]}

    def read_state(self):
        no_links(self.state_path, recursive=False)
        return json.loads(self.state_path.read_text(encoding='utf-8')) if self.state_path.exists() else None

    def snapshot(self):
        backup = self.root / 'backups' / (time.strftime('game-%Y%m%d-%H%M%S-') + str(time.time_ns()))
        backup.mkdir(parents=True, exist_ok=False)
        records = []
        for kind, root, scope in (('game', self.game, GAME_SCOPE), ('nr-work', self.nr / 'work', getattr(self, 'work_scope', WORK_SCOPE))):
            for name in scope:
                p = root / name
                entry = {'kind': kind, 'name': name, 'before': file_map(p)}
                if entry['before'] is not None:
                    copy_path(p, backup / kind / name)
                records.append(entry)
        state = {'schema_version': 1, 'status': 'backed-up', 'backup': str(backup),
                 'game': str(self.game_exe), 'nr': str(self.nr), 'records': records,
                 'runtime_validated': False}
        atomic_json(self.state_path, state)
        return state

    def restore(self, *, force=False):
        self.guard()
        state = self.read_state()
        if not state or state['game'] != str(self.game_exe) or state['nr'] != str(self.nr):
            raise ValueError('No matching integration backup')
        if state['status'] == 'restored':
            return {'ok': True, 'already_restored': True}
        backup = Path(state['backup']).resolve()
        if not backup.is_relative_to(self.root / 'backups'):
            raise ValueError('Invalid backup location')
        # Validate every backup and every conflict before deleting anything.
        for entry in state['records']:
            if entry['kind'] not in ('game', 'nr-work'):
                raise ValueError('Unknown backup record kind')
            root, scope = (self.game, GAME_SCOPE) if entry['kind'] == 'game' else (self.nr / 'work', WORK_SCOPE)
            if entry['name'] not in scope:
                raise ValueError('Invalid backup record name')
            if entry['before'] is not None and file_map(backup / entry['kind'] / entry['name']) != entry['before']:
                raise ValueError('Backup hash verification failed')
            if not force and 'after' in entry:
                current = file_map(root / entry['name'])
                # Logs and user-facing controls can change during gameplay. DLL changes cannot.
                if entry['name'] == 'OptiScaler' and current is not None and entry['after'] is not None:
                    # NR appends this exact runtime log. Every other payload file stays protected.
                    current = dict(current, files={k: v for k, v in current['files'].items() if k != 'nr-xess.log'})
                    expected = dict(entry['after'], files={k: v for k, v in entry['after']['files'].items() if k != 'nr-xess.log'})
                else:
                    expected = entry['after']
                if entry['name'] not in ('nr-xess.log', 'OptiScaler.ini', 'windows-profile.json', 'nr_settings.json', 'nr_trigger', 'dlss-nr') and current != expected:
                    raise ValueError(f'File changed after installation: {root / entry["name"]}')
        for entry in state['records']:
            if entry['kind'] == 'nr-work' and not getattr(self, 'restore_shared_work', True):
                continue
            root, scope = (self.game, GAME_SCOPE) if entry['kind'] == 'game' else (self.nr / 'work', WORK_SCOPE)
            scoped_remove(root, entry['name'], scope)
            if entry['before'] is not None:
                copy_path(backup / entry['kind'] / entry['name'], root / entry['name'])
        state['status'] = 'restored'
        atomic_json(self.state_path, state)
        return {'ok': True, 'restored': True, 'backup': str(backup)}

    def install(self, multiplier=3, enabled=True):
        self.preflight()
        native_dll = optiscaler_payload(self.root, self.package)
        ini = render_ini((self.package / 'OptiScaler.ini').read_text(encoding='utf-8-sig'), multiplier, enabled)
        state = self.snapshot()
        try:
            self.guard()
            state['status'] = 'installing'
            atomic_json(self.state_path, state)
            removed = self.core.uninstall(self.profile)
            if not removed.get('ok') or removed.get('missing_originals'):
                raise ValueError(f'Could not safely restore original FidelityFX: {removed}')
            shutil.copy2(native_dll, self.game / 'dxgi.dll')
            (self.game / 'OptiScaler.ini').write_text(ini, encoding='utf-8', newline='\n')
            companions = self.game / 'OptiScaler'
            companions.mkdir(exist_ok=False)
            for name in COMPANIONS:
                copy_path(self.package / 'OptiScaler' / name, companions / name)
            self.guard()
            validation = self.core.validate(self.profile)
            if not validation.get('ok'):
                raise ValueError('NR validation failed: ' + json.dumps(validation, ensure_ascii=False))
            installed = self.core.install(self.profile)
            if not installed.get('ok'):
                raise ValueError(f'NR installation failed: {installed}')
            if sha(companions / 'libxess.dll') != sha(self.nr / 'nr_xess.dll'):
                raise ValueError('The Intel NR proxy is not in the expected XeSS path')
            if sha(companions / 'libxess_nr_orig.dll') != sha(self.package / 'OptiScaler/libxess.dll'):
                raise ValueError('The original XeSS was not preserved')
            effect = self.core.set_effect(self.profile, True)
            if not effect.get('ok'):
                raise ValueError(f'Could not enable NR: {effect}')
            for entry in state['records']:
                root = self.game if entry['kind'] == 'game' else self.nr / 'work'
                entry['after'] = file_map(root / entry['name'])
            state.update(status='installed', multiplier=multiplier, fg_enabled=enabled, runtime_validated=False,
                         nr_check=validation, nr_install=installed)
            atomic_json(self.state_path, state)
            return {'ok': True, 'installed': True, 'multiplier': multiplier,
                    'runtime_validated': False, 'backup': state['backup'],
                    'instructions': 'Select FSR upscaling and disable native game FG; use borderless. End: XeMFG; Insert: NR; Home: NR on/off.'}
        except Exception as error:
            atomic_json(self.root / 'last-install-error.json', {'error': str(error)})
            try:
                restored = self.restore(force=True)
            except Exception as restore_error:
                state.update(status='restore-failed', error=str(error), restore_error=str(restore_error))
                atomic_json(self.state_path, state)
                raise RuntimeError(f'{error}; AUTOMATIC RESTORE FAILED: {restore_error}') from error
            raise RuntimeError(f'{error}; previous installation restored: {restored}') from error

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('preflight', 'install', 'status', 'restore'))
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument('--multiplier', type=int, default=3, choices=range(2, 7))
    args = parser.parse_args()
    integration = Integration(args.root)
    if args.action == 'preflight':
        result = integration.preflight()
    elif args.action == 'install':
        result = integration.install(args.multiplier)
    elif args.action == 'restore':
        result = integration.restore()
    else:
        result = integration.read_state() or {'status': 'not-installed'}
        result = {k: v for k, v in result.items() if k not in ('records', 'nr_check', 'nr_install')}
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
