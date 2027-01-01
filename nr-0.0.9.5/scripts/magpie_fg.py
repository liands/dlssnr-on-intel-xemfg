# SPDX-License-Identifier: GPL-3.0-or-later
"""Control only this NR copy's portable Magpie. Never installs files in games."""
from __future__ import annotations
import argparse
import copy
import contextlib
import ctypes
from ctypes import wintypes as W
import hashlib
import json
import math
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time

VERSION = '0.1.4-magpie-experimental'
MARKER = 'XeSSFG\\XeSS_FrameGeneration'
REQUIRED = {'Magpie.exe', 'Microsoft.UI.Xaml.dll', 'resources.pri', 'libxess_fg.dll',
            'libxell.dll', 'libxell_intel.dll', 'effects/Bilinear.hlsl', 'effects/XeSSFG/XeSS_FrameGeneration.hlsl'}


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(tmp, path)


def load(path, default=None):
    return json.loads(path.read_text(encoding='utf-8-sig')) if path.exists() else default


def root_check(root):
    root = Path(root).resolve()
    project = load(root / 'project.json', {})
    active = Path(project.get('active_nr_path', ''))
    active = (active if active.is_absolute() else root / active).resolve()
    if active.parent != root or not active.name.startswith('nr-') or not active.is_dir():
        raise ValueError('Cópia NR inválida / Invalid NR copy.')
    runtime_path = Path(project.get('magpie_integration', {}).get('runtime', ''))
    if (runtime_path if runtime_path.is_absolute() else root / runtime_path).resolve() != root / 'magpie':
        raise ValueError('Esta cópia não está configurada para Magpie / Not a Magpie copy.')
    # Refuse junctions pointing out of this independent copy.
    for relative in ('magpie', 'magpie/config', 'magpie/config/v4e', 'magpie-bridge', 'magpie-bridge/work'):
        if not (root / relative).resolve().is_relative_to(root):
            raise ValueError('Diretório portátil redirecionado para fora da cópia.')
    return root


def runtime(root):
    folder = root / 'magpie'
    manifest = load(folder / 'integration-manifest.json', {})
    files = manifest.get('sha256', {})
    if not REQUIRED.issubset(files):
        raise ValueError('Manifesto Magpie incompleto / Incomplete Magpie manifest.')
    for rel, expected in files.items():
        file = (folder / rel).resolve()
        if not file.is_relative_to(folder.resolve()) or file.is_symlink():
            raise ValueError('Caminho de runtime inválido / Invalid runtime path.')
        with file.open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != expected:
            raise ValueError('Integridade divergente / Integrity mismatch: ' + rel)
    if not (folder / 'config/v4e/config.json').is_file():
        raise ValueError('Configuração portátil ausente; execute a preparação desta build.')
    return folder


class Windows:
    """Documented Win32 APIs for process ownership and game-window matching."""
    def __init__(self):
        self.k = ctypes.WinDLL('kernel32', use_last_error=True)
        self.u = ctypes.WinDLL('user32', use_last_error=True)
        self.k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
        self.k.OpenProcess.restype = W.HANDLE
        self.k.CloseHandle.argtypes = [W.HANDLE]
        self.k.QueryFullProcessImageNameW.argtypes = [W.HANDLE, W.DWORD, W.LPWSTR, ctypes.POINTER(W.DWORD)]
        self.k.GetProcessTimes.argtypes = [W.HANDLE, *([ctypes.POINTER(W.FILETIME)] * 4)]
        self.u.GetWindowThreadProcessId.argtypes = [W.HWND, ctypes.POINTER(W.DWORD)]
        self.u.IsWindowVisible.argtypes = [W.HWND]
        self.u.GetClassNameW.argtypes = [W.HWND, W.LPWSTR, ctypes.c_int]
        self.u.GetWindowTextW.argtypes = [W.HWND, W.LPWSTR, ctypes.c_int]
        self.u.GetClientRect.argtypes = [W.HWND, ctypes.POINTER(W.RECT)]
        self.u.RegisterWindowMessageW.argtypes = [W.LPCWSTR]
        self.u.RegisterWindowMessageW.restype = W.UINT
        self.u.PostMessageW.argtypes = [W.HWND, W.UINT, W.WPARAM, W.LPARAM]
        self.enum_type = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
        self.u.EnumWindows.argtypes = [self.enum_type, W.LPARAM]

    def identity_handle(self, handle):
        buf = ctypes.create_unicode_buffer(32768)
        size = W.DWORD(len(buf))
        if not self.k.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return None
        times = [W.FILETIME() for _ in range(4)]
        if not self.k.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
            return None
        return {'path': buf.value, 'created': (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime}

    def identity(self, pid):
        handle = self.k.OpenProcess(0x1000, False, int(pid))
        if not handle:
            return None
        try:
            return self.identity_handle(handle)
        finally:
            self.k.CloseHandle(handle)

    def processes(self):
        class Entry(ctypes.Structure):
            _fields_ = [('size', W.DWORD), ('usage', W.DWORD), ('pid', W.DWORD),
                        ('heap', ctypes.c_size_t), ('module', W.DWORD), ('threads', W.DWORD),
                        ('parent', W.DWORD), ('priority', W.LONG), ('flags', W.DWORD), ('exe', W.WCHAR * 260)]
        self.k.CreateToolhelp32Snapshot.argtypes = [W.DWORD, W.DWORD]
        self.k.CreateToolhelp32Snapshot.restype = W.HANDLE
        self.k.Process32FirstW.argtypes = self.k.Process32NextW.argtypes = [W.HANDLE, ctypes.POINTER(Entry)]
        snapshot = self.k.CreateToolhelp32Snapshot(2, 0)
        if snapshot == ctypes.c_void_p(-1).value:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            entry = Entry(); entry.size = ctypes.sizeof(entry)
            more = self.k.Process32FirstW(snapshot, ctypes.byref(entry))
            result = []
            while more:
                result.append((int(entry.pid), entry.exe))
                more = self.k.Process32NextW(snapshot, ctypes.byref(entry))
            return result
        finally:
            self.k.CloseHandle(snapshot)

    def windows(self):
        result = []
        @self.enum_type
        def callback(hwnd, _):
            pid = W.DWORD()
            self.u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            cls = ctypes.create_unicode_buffer(512); title = ctypes.create_unicode_buffer(1024)
            self.u.GetClassNameW(hwnd, cls, len(cls)); self.u.GetWindowTextW(hwnd, title, len(title))
            rect = W.RECT(); self.u.GetClientRect(hwnd, ctypes.byref(rect))
            result.append({'hwnd': int(hwnd), 'pid': pid.value, 'class': cls.value, 'title': title.value,
                           'visible': bool(self.u.IsWindowVisible(hwnd)),
                           'area': max(0, rect.right - rect.left) * max(0, rect.bottom - rect.top)})
            return True
        if not self.u.EnumWindows(callback, 0):
            raise ctypes.WinError(ctypes.get_last_error())
        return result

    def message(self, pid, identity, message):
        # Hold the verified process handle until after posting. No broadcasts or forced kills.
        handle = self.k.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        try:
            if self.identity_handle(handle) != identity:
                return False
            windows = [w for w in self.windows() if w['pid'] == pid and w['class'] in
                       ('Magpie_Main', 'Magpie_NotifyIcon', 'Magpie_Hotkey')]
            if not windows:
                return False
            msg = self.u.RegisterWindowMessageW(message)
            if not msg or not self.u.PostMessageW(windows[0]['hwnd'], msg, 0, 0):
                raise ctypes.WinError(ctypes.get_last_error())
            return True
        finally:
            self.k.CloseHandle(handle)


def owned(root, state, api):
    if not state or not isinstance(state.get('pid'), int) or state['pid'] <= 0:
        return False
    identity = api.identity(state['pid'])
    return bool(identity and identity == state.get('identity') and
                Path(identity['path']).resolve() == root / 'magpie/Magpie.exe')


def state_path(root):
    return root / 'magpie-bridge/work/session.json'


def game_window(game, api):
    game = Path(game).resolve()
    if not game.is_file() or game.suffix.lower() != '.exe':
        raise ValueError('Selecione o .exe do jogo no Setup / Select the game executable in Setup.')
    matches = []
    for window in api.windows():
        if not window['visible'] or window['area'] < 4096:
            continue
        identity = api.identity(window['pid'])
        if identity and Path(identity['path']).resolve() == game:
            matches.append({**window, 'path': identity['path']})
    if not matches:
        raise ValueError('Abra o jogo selecionado em janela/sem bordas antes de iniciar / Open the selected game window first.')
    return max(matches, key=lambda w: w['area'])


def base_config():
    return {'language': 'en-us', 'alwaysRunAsAdmin': False, 'adminStartupDefaultsVersion': 1,
            'adminAutoStartDefaultsVersion': 1, 'autoCheckForUpdates': False, 'checkForPreviewUpdates': False,
            'showNotifyIcon': True, 'developerMode': False, 'debugMode': False, 'benchmarkMode': False,
            'smoothMotionCompatibilityMode': False, 'experimentalFrameRefreshVersion': 1,
            'experimentalProfileScopeVersion': 1, 'experimentalProfileFrameSyncVersion': 1,
            'experimentalXeSSFGSettingsVersion': 1, 'experimentalOpticalFlowDefaultsVersion': 1,
            'experimentalDepthRemovalVersion': 1,
            'experimentalDlssnrSettingsVersion': 2, 'experimentalDlssSrSettingsVersion': 1,
            'scalingModes': [
                {'name': 'NR bridge - preview (no FG)', 'effects': [{'name': 'Bilinear'}]},
                {'name': 'NR bridge - XeSS FG 2x', 'effects': [{'name': MARKER,
                 'parameters': {'multiplier': 2.0, 'opticalFlowMethod': 0.0, 'amdOpticalFlowMode': 1.0,
                                'nvidiaOpticalFlowQuality': 2.0}}]}],
            'profiles': [profile()]}


def profile():
    return {'scalingMode': 0, 'captureMethod': 0, 'allowScalingMaximized': True,
            'stopEffectsOnTaskSwitch': True, 'parameterFocusSwitching': False,
            'gpuPriority': 1, 'cpuPriority': 0, 'publicationBufferMode': 0,
            'graphicsCardId': {'idx': -1, 'vendorId': 0, 'deviceId': 0},
            'frameRefresh': {'contentMode': 0, 'contentRate': 60.0, 'pacing': 0,
                             'cursorMode': 1, 'idleEnabled': False, 'vrrEnabled': False,
                             'syncMode': 0, 'targetFrameQueue': 0},
            'rtss': {'scope': 0}}


def configuration(root, mode, window=None, game3d=False):
    path = root / 'magpie/config/v4e/config.json'
    previous = load(path, {})
    config = base_config()
    # Preserve harmless appearance/shortcuts; managed modes/profiles are deliberately deterministic.
    for key in ('language', 'theme', 'shortcuts', 'overlay', 'countdownSeconds'):
        if key in previous:
            config[key] = previous[key]
    # Keep a valid native action for the session-scoped End bridge. Bare keys are rejected upstream.
    config.setdefault('shortcuts', {})['profiler'] = 0xC50  # Alt+Shift+P remains an alias.
    if window:
        target = profile()
        target.update(name='NR bridge - selected game', packaged=False,
                      pathRule=window['path'], classNameRule=window['class'], launcherPath='',
                      autoScale=1 if mode in ('preview', 'start') else 0,
                      scalingMode=1 if mode == 'start' else 0)
        target['3DGameMode'] = bool(game3d)
        if game3d:
            target['adjustCursorSpeed'] = False
        rate = pacing_settings(root)
        if rate['mode'] == 'custom':
            target['frameRefresh'].update(contentMode=2, contentRate=rate['base_fps'])
        if rate['mode'] != 'auto' and rate['allow_tearing']:
            target['frameRefresh']['syncMode'] = 2  # Native AllowTearing; VRR stays disabled.
        config['profiles'].append(target)
    if path.exists():
        atomic(root / 'magpie-bridge/work/previous-config.json', previous)
    atomic(path, config)
    return config


def pacing_settings(root):
    value = load(root / 'magpie-bridge/work/pacing.json', {'mode': 'auto', 'base_fps': 60.0})
    validate_pacing(value['mode'], value['base_fps'])
    allow_tearing = value.get('allow_tearing', True)
    if not isinstance(allow_tearing, bool):
        raise ValueError('Opção AllowTearing inválida / Invalid AllowTearing option.')
    return {'mode': value['mode'], 'base_fps': float(value['base_fps']), 'allow_tearing': allow_tearing}


def validate_pacing(mode, base_fps):
    if mode not in ('auto', 'custom', 'unlimited'):
        raise ValueError('Modo de cadência inválido / Invalid pacing mode.')
    if isinstance(base_fps, bool) or not isinstance(base_fps, (float, int)) or not math.isfinite(base_fps) or not 15 <= base_fps <= 360:
        raise ValueError('FPS base deve estar entre 15 e 360 / Base FPS must be between 15 and 360.')


def save_pacing_settings(root, mode, base_fps, api, allow_tearing=None):
    validate_pacing(mode, base_fps)
    if allow_tearing is None:
        allow_tearing = pacing_settings(root)['allow_tearing']
    if not isinstance(allow_tearing, bool):
        raise ValueError('Opção AllowTearing inválida / Invalid AllowTearing option.')
    if any(name.casefold() == 'magpie.exe' for _, name in api.processes()):
        raise ValueError('Pare o Magpie antes de mudar a cadência / Stop Magpie before changing pacing.')
    manifest = load(root / 'magpie/integration-manifest.json', {})
    if manifest.get('pacing_adapter', {}).get('api_version') != 1:
        raise ValueError('Adaptador de cadência não instalado / Pacing adapter is not installed.')
    path = root / 'magpie-bridge/work/pacing.json'
    value = {'mode': mode, 'base_fps': float(base_fps), 'allow_tearing': allow_tearing}
    if load(path) != value:
        atomic(path, value)
    return value


def pacing_environment(root):
    # Only the child Magpie receives this setting; no global environment or registry writes.
    environment = dict(os.environ)
    environment['NR_MAGPIE_PACING'] = pacing_settings(root)['mode']
    return environment


CORNERS = {'top-left': (0, 0), 'top-right': (2, 0),
           'bottom-left': (0, 2), 'bottom-right': (2, 2)}


def overlay_settings(root):
    """Read the native portable config, so in-game edits are reflected in Setup."""
    config = load(root / 'magpie/config/v4e/config.json', {})
    overlay = config.get('overlay', {})
    profiler = overlay.get('profiler', {})
    window = overlay.get('windows', {}).get('profiler', {})
    corner = next((name for name, axes in CORNERS.items()
                   if (window.get('hArea'), window.get('vArea')) == axes), 'custom')
    return {'corner': corner, 'compact': bool(profiler.get('compactHud', False)),
            'gpu': bool(profiler.get('compactShowGpu', True)),
            'opacity': round(float(profiler.get('opacity', .9)) * 100),
            'scale': round(float(window.get('zoom', 1.0)) * 100)}


def save_overlay_settings(root, values, api):
    """Patch only the five requested profiler preferences, preserving advanced settings."""
    corner = values.get('corner')
    if corner not in (*CORNERS, 'custom'):
        raise ValueError('Posição do profiler inválida / Invalid profiler corner.')
    for key in ('compact', 'gpu'):
        if not isinstance(values.get(key), bool):
            raise ValueError('Opção do profiler inválida / Invalid profiler option: ' + key)
    for key, lower, upper in (('opacity', 35, 100), ('scale', 75, 160)):
        value = values.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or not lower <= value <= upper:
            raise ValueError('Valor do profiler inválido / Invalid profiler value: ' + key)
    # Magpie saves asynchronously. Never race its writer or restart the user's capture.
    if any(name.casefold() == 'magpie.exe' for _, name in api.processes()):
        raise ValueError('Pare o Magpie antes de salvar. O jogo pode continuar aberto. / Stop Magpie before saving; the game may stay open.')
    path = root / 'magpie/config/v4e/config.json'
    config = load(path)
    if not isinstance(config, dict):
        raise ValueError('Configuração portátil ausente ou inválida / Invalid portable configuration.')
    patched = copy.deepcopy(config)
    overlay = patched.setdefault('overlay', {})
    profiler = overlay.setdefault('profiler', {})
    window = overlay.setdefault('windows', {}).setdefault('profiler', {})
    profiler.update(compactHud=values['compact'], compactShowGpu=values['gpu'], opacity=values['opacity'] / 100)
    window['zoom'] = values['scale'] / 100
    if corner != 'custom':
        h_area, v_area = CORNERS[corner]
        window.update(hArea=h_area, vArea=v_area, hPos=16.0, vPos=16.0)
    atomic(root / 'magpie-bridge/work/previous-profiler-config.json', config)
    atomic(path, patched)
    return overlay_settings(root)


def status(root, api):
    state = load(state_path(root))
    live = owned(root, state, api)
    return {'is_alive': live, 'state': 'ready' if live else 'idle',
            'mode': state.get('mode') if state else None, 'game': state.get('game') if state else None,
            'pid': state.get('pid') if live else None,
            'pacing': state.get('pacing') if state else pacing_settings(root),
            'log': str(root / 'magpie/logs/magpie.log'),
            'note': 'Processo ativo não comprova captura ou FPS; confira o profiler do Magpie.'}


def compatibility(root, game):
    scripts = str(Path(__file__).resolve().parent)
    if scripts not in sys.path:
        sys.path.insert(0, scripts)  # The bundled interpreter runs with an isolated module path.
    from game_library import fg_state
    project = load(root / 'project.json', {})
    # Metadata-free legacy callers retain discovery fallback; normal execution has passed root_check.
    nr_root = Path(project.get('active_nr_path', root / 'nr-0.0.8'))
    nr_root = (nr_root if nr_root.is_absolute() else root / nr_root).resolve()
    if nr_root.parent != root:
        raise ValueError('Cópia NR inválida / Invalid NR copy.')
    blocked = bool(game and fg_state({'exe': game, 'ways': []}, nr_root)['xemfg_installed'])
    return {'blocked': blocked, 'reason': 'native_xemfg_installed' if blocked else None}


def require_capture_allowed(root, game):
    if compatibility(root, game)['blocked']:
        raise ValueError('Magpie bloqueado: XeMFG DX12 já instalado neste jogo. Remova o XeMFG antes de usar esta rota / Magpie blocked: native XeMFG is installed; remove it before using capture FG.')


def configure_game(root, game, api, game3d=False):
    require_capture_allowed(root, game)
    game = Path(game).resolve()
    if not game.is_file() or game.suffix.lower() != '.exe':
        raise ValueError('Selecione o .exe do jogo no Setup / Select the game executable in Setup.')
    if any(name.casefold() == 'magpie.exe' for _, name in api.processes()):
        raise ValueError('Pare o Magpie antes de configurar / Stop Magpie before configuring.')
    runtime(root)
    config = configuration(root, 'open', {'path': str(game), 'class': ''}, game3d)
    selected = {'game': str(game), 'directory': str(game.parent), 'game3d': bool(game3d),
                'pacing': pacing_settings(root), 'version': VERSION}
    atomic(root / 'magpie-bridge/work/selected-game.json', selected)
    registry = load(root / 'magpie-bridge/work/installed-games.json', {'games': {}})
    registry['games'][str(game).casefold()] = selected
    atomic(root / 'magpie-bridge/work/installed-games.json', registry)
    return {'state': 'configured', **selected, 'automatic_capture': False}


def remove_game(root, game, api):
    if not game or Path(game).suffix.lower() != '.exe':
        raise ValueError('Selecione o .exe no Setup / Select the Setup executable.')
    if any(name.casefold() == 'magpie.exe' for _, name in api.processes()):
        raise ValueError('Pare o Magpie antes de remover / Stop Magpie before removing.')
    key = str(Path(game).resolve()).casefold()
    path = root / 'magpie/config/v4e/config.json'
    config = load(path, {})
    profiles = config.get('profiles', [])
    kept = [p for p in profiles if not (p.get('name') == 'NR bridge - selected game'
            and str(p.get('pathRule', '')).casefold() == key)]
    if len(kept) != len(profiles):
        config['profiles'] = kept
        atomic(path, config)
    registry = load(root / 'magpie-bridge/work/installed-games.json', {'games': {}})
    registry['games'][key] = None  # Tombstone also overrides a legacy selected-game entry.
    atomic(root / 'magpie-bridge/work/installed-games.json', registry)
    return {'state': 'removed', 'game': str(Path(game).resolve())}


def start(root, game, mode, api, game3d=False):
    if mode != 'open':
        require_capture_allowed(root, game)
    state = load(state_path(root))
    if owned(root, state, api):
        if mode == 'open':
            if not api.message(state['pid'], state['identity'], 'WM_MAGPIE_SHOWME'):
                raise ValueError('Magpie ainda iniciando; tente novamente / Magpie is still starting.')
            return status(root, api)
        raise ValueError('Pare o Magpie antes de trocar de modo/jogo / Stop Magpie before changing mode/game.')
    for pid, name in api.processes():
        if name.casefold() in ('magpie.exe', 'nr-rife.exe'):
            raise ValueError('Feche o outro Magpie/RIFE antes de iniciar / Close the other Magpie/RIFE first: ' + str(pid))
    folder = runtime(root)
    window = game_window(game, api) if mode != 'open' else None
    configuration(root, mode, window, game3d)
    command = [str(folder / 'Magpie.exe')]
    if mode != 'open':
        command.append('-t')
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 5 if mode == 'open' else 0
    process = subprocess.Popen(command, cwd=folder, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, startupinfo=startup,
                               env=pacing_environment(root))
    identity = api.identity(process.pid)
    if not identity:
        raise ValueError('Magpie encerrou ao iniciar; consulte magpie/logs / Magpie exited at startup.')
    state = {'pid': process.pid, 'identity': identity, 'mode': mode, 'game': window['path'] if window else None,
             'window_class': window['class'] if window else None, 'version': VERSION, 'game3d': bool(game3d),
             'pacing': pacing_settings(root)}
    atomic(state_path(root), state)
    # Briefly detect loader errors. Rendering only starts after the user returns to the game.
    if process.poll() is not None:
        raise ValueError('Magpie encerrou ao iniciar; consulte magpie/logs / Magpie exited at startup.')
    if mode != 'open':
        bridge = subprocess.Popen([sys.executable, '-B', str(Path(__file__).resolve()), 'hotkey-bridge',
                    '--root', str(root), '--bridge-owner', str(state['pid']),
                    '--bridge-created', str(identity['created'])], cwd=root,
                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW)
        state['hotkey_bridge_pid'] = bridge.pid
        atomic(state_path(root), state)
    return status(root, api)


def hotkey_target_allowed(state, foreground_identity):
    if not foreground_identity:
        return False
    path = Path(foreground_identity['path']).resolve()
    return path == Path(state['game']).resolve() or foreground_identity == state['identity']


def dispatch_profiler(root, state, api, foreground_pid):
    if not owned(root, state, api) or not hotkey_target_allowed(state, api.identity(foreground_pid)):
        return False
    # The native handler validates its registered Profiler action and applies its debounce.
    hwnd = api.u.FindWindowExW(W.HWND(-3), None, 'Magpie_Hotkey', None)
    if not hwnd:
        return False
    pid = W.DWORD()
    api.u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value != state['pid']:
        return False
    return bool(api.u.PostMessageW(hwnd, 0x0312, 3, 0))  # WM_HOTKEY, ShortcutAction::Profiler.


def hotkey_bridge(root, owner_pid, owner_created, api):
    api.u.GetAsyncKeyState.argtypes = [ctypes.c_int]
    api.u.GetAsyncKeyState.restype = W.SHORT
    api.u.GetForegroundWindow.restype = W.HWND
    api.u.FindWindowExW.argtypes = [W.HWND, W.HWND, W.LPCWSTR, W.LPCWSTR]
    api.u.FindWindowExW.restype = W.HWND
    down = bool(api.u.GetAsyncKeyState(0x23) & 0x8000)
    last_check = 0.0
    state = None
    while True:
        now = time.monotonic()
        if now - last_check >= .25:
            state = load(state_path(root))
            if not state or state.get('pid') != owner_pid or state.get('identity', {}).get('created') != owner_created or not owned(root, state, api):
                return {'state': 'bridge-stopped'}
            last_check = now
        pressed = bool(api.u.GetAsyncKeyState(0x23) & 0x8000)
        if pressed and not down and not any(api.u.GetAsyncKeyState(key) & 0x8000 for key in (0x10, 0x11, 0x12, 0x5B, 0x5C)):
            foreground = api.u.GetForegroundWindow()
            pid = W.DWORD()
            api.u.GetWindowThreadProcessId(foreground, ctypes.byref(pid))
            dispatch_profiler(root, state, api, pid.value)
        down = pressed
        time.sleep(.008)


def stop(root, api):
    state = load(state_path(root))
    if not owned(root, state, api):
        return status(root, api)
    if not api.message(state['pid'], state['identity'], 'WM_MAGPIE_QUIT'):
        raise ValueError('Não foi possível solicitar parada; tente novamente / Could not request shutdown; retry.')
    deadline = time.monotonic() + 5
    while owned(root, state, api) and time.monotonic() < deadline:
        time.sleep(0.1)
    if owned(root, state, api):
        raise ValueError('Magpie está encerrando. Não foi forçado a fechar / Magpie is still shutting down.')
    # Disable the automatic target even if the user later starts Magpie directly.
    path = root / 'magpie/config/v4e/config.json'
    config = load(path, {})
    for target in config.get('profiles', []):
        target['autoScale'] = 0
    atomic(path, config)
    return status(root, api)


@contextlib.contextmanager
def lock(root):
    path = root / 'magpie-bridge/work/control.lock'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as stream:
        if stream.tell() == 0:
            stream.write(b'0'); stream.flush()
        stream.seek(0)
        try:
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise ValueError('Outra ação Magpie em andamento / Another Magpie action is running.') from exc
        try:
            yield
        finally:
            stream.seek(0); msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('start', 'preview', 'open', 'status', 'stop', 'verify', 'settings', 'configure-overlay', 'pacing', 'configure-pacing', 'configure-game', 'remove-game', 'compatibility', 'hotkey-bridge'))
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--game', default='')
    parser.add_argument('--game3d', action='store_true', help='Use the upstream 3D game mouse-capture mode.')
    parser.add_argument('--corner', choices=(*CORNERS, 'custom'), default='custom')
    parser.add_argument('--compact', type=int, choices=(0, 1), default=0)
    parser.add_argument('--gpu', type=int, choices=(0, 1), default=1)
    parser.add_argument('--opacity', type=int, default=90)
    parser.add_argument('--scale', type=int, default=100)
    parser.add_argument('--pacing-mode', choices=('auto', 'custom', 'unlimited'), default='auto')
    parser.add_argument('--base-fps', type=float, default=60)
    parser.add_argument('--allow-tearing', type=int, choices=(0, 1), default=None)
    parser.add_argument('--bridge-owner', type=int, default=0)
    parser.add_argument('--bridge-created', type=int, default=0)
    args = parser.parse_args()
    try:
        root = root_check(args.root)
        api = Windows()
        if args.action == 'hotkey-bridge':
            result = hotkey_bridge(root, args.bridge_owner, args.bridge_created, api)
        elif args.action == 'compatibility':
            result = compatibility(root, args.game)
        elif args.action == 'pacing':
            result = {'pacing': pacing_settings(root)}
        elif args.action == 'settings':
            result = {'settings': overlay_settings(root)}
        elif args.action == 'status':
            result = status(root, api)
        else:
            with lock(root):
                if args.action == 'configure-game':
                    result = configure_game(root, args.game, api, args.game3d)
                elif args.action == 'remove-game':
                    result = remove_game(root, args.game, api)
                elif args.action == 'configure-pacing':
                    result = {'pacing': save_pacing_settings(root, args.pacing_mode, args.base_fps, api,
                              None if args.allow_tearing is None else bool(args.allow_tearing))}
                elif args.action == 'configure-overlay':
                    result = {'settings': save_overlay_settings(root, {'corner': args.corner,
                              'compact': bool(args.compact), 'gpu': bool(args.gpu),
                              'opacity': args.opacity, 'scale': args.scale}, api)}
                elif args.action == 'verify':
                    runtime(root); result = {'state': 'verified', 'version': VERSION}
                elif args.action == 'stop':
                    result = stop(root, api)
                else:
                    result = start(root, args.game, args.action, api, args.game3d)
        print(json.dumps({'ok': True, 'magpie': result}, ensure_ascii=False))
        return 0
    except Exception as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
