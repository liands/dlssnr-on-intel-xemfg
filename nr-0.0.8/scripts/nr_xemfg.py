"""XeMFG actions for the existing NR Windows UI. No game writes on discovery/status."""
from __future__ import annotations
from contextlib import contextmanager
import importlib.util
import configparser
import json
import os
from pathlib import Path
import re
import sys
import time


def project_root(nr_root):
    nr_root = Path(nr_root).resolve()
    root = nr_root.parent
    config = json.loads((root / 'project.json').read_text(encoding='utf-8-sig'))
    active = Path(config['active_nr_path'])
    if (active if active.is_absolute() else root / active).resolve() != nr_root:
        raise ValueError('Open NR-Setup.exe from the extracted application folder')
    return root


def installer(root):
    name = '_nr_unified_installer'
    module = sys.modules.get(name)
    if module is None or Path(module.__file__).resolve() != root / 'unified_setup.py':
        spec = importlib.util.spec_from_file_location(name, root / 'unified_setup.py')
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return module


def integration(profile, core):
    root = project_root(profile.root)
    from framegen_component import FrameGeneration
    u = installer(root)
    return FrameGeneration(u.Integration(root, core=core, profile=profile), u)


@contextmanager
def mutation_lock(root):
    # The OS releases the byte lock on process death; no stale PID lock after a crash.
    path = root / 'integrations' / 'application.lock'
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open('a+b')
    try:
        stream.seek(0, 2)
        if stream.tell() == 0:
            stream.write(b'0'); stream.flush()
        stream.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        stream.close()
        raise ValueError('Outra operação de NR ou Frame Generation está em andamento.') from exc
    try:
        yield
    finally:
        stream.close()


def tail(path, limit=131072):
    try:
        with Path(path).open('rb') as stream:
            stream.seek(0, 2)
            stream.seek(max(0, stream.tell() - limit))
            return stream.read().decode('utf-8-sig', errors='replace')
    except OSError:
        return ''


def diagnose(item):
    state = item.read_state()
    result = {'installed': bool(state and state['status'] == 'installed'),
              'game': str(item.game_exe), 'message': 'Frame Generation não está instalado neste jogo. NR é independente.'}
    if state and state.get('status') in ('installing', 'restore-failed'):
        result['message'] = 'Operação interrompida. Use Remover FG para recuperar o estado anterior.'
    if not result['installed']:
        return result
    result.update(multiplier=state.get('multiplier', 3), fg_enabled=state.get('fg_enabled', True),
                  backup=state['backup'], manifest=str(item.state_path))
    ini = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        ini.read_string((item.game / 'OptiScaler.ini').read_text(encoding='utf-8-sig'))
        if ini.get('FrameGen', 'Enabled', fallback='auto').casefold() in ('false', '0'):
            result['fg_enabled'] = False
        count = ini.get('XeFG', 'InterpolationCount', fallback='auto')
        if count.isdigit() and 1 <= int(count) <= 3:
            result['multiplier'] = int(count) + 1
    except (OSError, configparser.Error):
        pass
    # Never confuse DLLs being present with actual interpolation.
    logpath = item.game / 'OptiScaler.log'
    log = tail(logpath)
    successes = re.findall(r'LastPresentStatus: framesPresented=(\d+), frameGenResult=SUCCESS, enabled=1', log)
    recent = logpath.is_file() and time.time() - logpath.stat().st_mtime < 20
    frames = int(successes[-1]) if successes else 0
    result.update(log_recent=recent, last_frames_presented=frames)
    if not result['fg_enabled']:
        message = 'Frame Generation instalado e desativado. NR é gerenciado separadamente no Setup.'
    elif frames > 1:
        message = f'Instalado. Último registro: {frames} quadros apresentados com sucesso.'
        message += ' Log recente.' if recent else ' Registro histórico; abra o jogo para atualizar.'
    else:
        message = 'Instalado; geração de quadros ainda não confirmada pelos logs.'
    errors = [line for line in log.splitlines() if 'D3D12InitFromSwapChainDesc error' in line or 'SetNumInterpolatedFrames error' in line]
    if errors and not successes:
        message += '\n' + errors[-1]
    result['message'] = message
    return result


def perform_nr(action, profile, core, callback):
    if not (Path(profile.root).parent / 'project.json').is_file():
        return callback(profile)
    values = profile.to_dict(); values['api'] = 'd3d12'
    item = integration(core.Profile.from_dict(values), core)
    with mutation_lock(item.root):
        state = item.read_state()
        if state and state['status'] in ('installing', 'restore-failed'):
            raise ValueError('Recupere a operação interrompida na aba de Frame Generation primeiro.')
        if not state or state['status'] != 'installed':
            return callback(profile)
        if profile.api != 'd3d12':
            raise ValueError('O FG deste jogo é DX12. Selecione DirectX 12 para gerenciar o NR junto dele.')
        return item.nr_action(action, callback)


def configure(item, multiplier, enabled):
    item.guard()
    state = item.read_state()
    if not state or state['status'] != 'installed':
        raise ValueError('Instale somente o Frame Generation nesta aba primeiro.')
    u = installer(item.root)
    dll = next(e for e in state['records'] if e['kind'] == 'game' and e['name'] == 'dxgi.dll')
    if u.file_map(item.game / 'dxgi.dll') != dll['after']:
        raise ValueError('A DLL instalada foi alterada por outro programa; a configuração foi preservada.')
    path = item.game / 'OptiScaler.ini'
    previous = path.read_bytes()
    rendered = u.render_ini(previous.decode('utf-8-sig'), multiplier, enabled)
    backup = item.root / 'backups' / ('settings-' + str(time.time_ns()))
    backup.mkdir(parents=True)
    u.copy_path(path, backup / path.name)
    # A legacy installation is recognized in memory before its component manifest exists.
    # Back up that effective state, while retaining whether a persistent file existed.
    persistent_before = item.state_path.read_bytes() if item.state_path.is_file() else None
    (backup / 'state.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    try:
        item.guard()
        temporary = path.with_suffix('.ini.nr-new')
        temporary.write_text(rendered, encoding='utf-8')
        os.replace(temporary, path)
        state.update(multiplier=multiplier, fg_enabled=enabled, runtime_validated=False)
        for entry in state['records']:
            if entry['kind'] == 'game' and entry['name'] == 'OptiScaler.ini':
                entry['after'] = u.file_map(path)
        u.atomic_json(item.state_path, state)
    except Exception:
        path.write_bytes(previous)
        if persistent_before is None:
            item.state_path.unlink(missing_ok=True)
        else:
            item.state_path.write_bytes(persistent_before)
        raise
    return {'ok': True, 'message': 'Configuração salva. Abra o jogo para usar as opções escolhidas.'}


def dispatch(action, profile, values, core):
    item = integration(profile, core)
    multiplier = values.get('fg_multiplier', 3)
    enabled = values.get('fg_enabled', True)
    if type(multiplier) is not int or multiplier not in (2, 3, 4) or type(enabled) is not bool:
        raise ValueError('Escolha 2×, 3× ou 4× e um estado válido para FG.')
    if action == 'xemfg-status':
        return {'ok': True, 'xemfg': diagnose(item)}
    with mutation_lock(item.root):
        if action == 'xemfg-check':
            from framegen_component import UnsupportedGame
            try:
                result = item.preflight()
            except UnsupportedGame as error:
                result = {'ok': False, 'error': str(error),
                          'xemfg': {'compatibility': 'unsupported', 'message': str(error)}}
            else:
                result['xemfg'] = {'compatibility': 'experimental'}
        elif action == 'xemfg-install':
            from framegen_component import UnsupportedGame
            try:
                result = item.install(multiplier, enabled)
            except UnsupportedGame as error:
                result = {'ok': False, 'error': str(error),
                          'xemfg': {'compatibility': 'unsupported', 'message': str(error)}}
        elif action == 'xemfg-configure':
            result = configure(item, multiplier, enabled)
        elif action == 'xemfg-restore':
            result = item.restore()
        else:
            raise ValueError('Unknown XeMFG action')
    diagnostic = diagnose(item)
    diagnostic.update(result.get('xemfg', {}))
    result['xemfg'] = diagnostic
    return result
