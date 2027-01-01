"""Independent Frame Generation ownership; NR remains managed by the NR setup backend."""
from contextlib import contextmanager
import copy
import hashlib
import json
from pathlib import Path
import shutil
import time


class UnsupportedGame(ValueError):
    """The selected game cannot use the current Frame Generation integration."""


class FrameGeneration:
    def __init__(self, item, utilities):
        self.item, self.u = item, utilities
        key = hashlib.sha256(str(item.game).casefold().encode('utf-8')).hexdigest()[:24]
        self.state_path = item.root / 'components' / key / 'framegen.json'

    def __getattr__(self, name):
        return getattr(self.item, name)

    def persistent_state(self):
        self.u.no_links(self.state_path, recursive=False)
        state = json.loads(self.state_path.read_text(encoding='utf-8')) if self.state_path.exists() else None
        if state and (Path(state['game']).resolve() != self.game_exe or Path(state['nr']).resolve() != self.nr):
            raise ValueError('Manifesto de FG pertence a outro executável ou aplicativo.')
        return state

    def read_state(self):
        state = self.persistent_state()
        if state is not None:
            return state
        legacy = self.item.read_state()
        if legacy and legacy.get('status') in ('installed', 'installing', 'restore-failed'):
            state = copy.deepcopy(legacy)
            state['legacy_reference'] = str(self.item.state_path)
            return state
        return None

    def nr_present(self):
        folder = self.game / 'dlss-nr'
        if not folder.exists():
            return False
        owner = self.core._installation_owner(folder)
        if not owner or Path(owner.get('root', '')).resolve() != self.nr or Path(owner.get('game_exe', '')).resolve() != self.game_exe:
            raise ValueError('O NR existente não pertence a este perfil. Use o Setup correspondente antes de alterar o FG.')
        return True

    def _native_profile(self, *, xess):
        values = self.profile.to_dict()
        values['upscaler'] = 'xess' if xess else 'auto'
        return self.core.Profile.from_dict(values)

    def _require(self, result, action):
        if not result.get('ok') or result.get('missing_originals'):
            raise ValueError(f'{action}: {result}')
        return result

    def _nr_files_outside_scope(self):
        present = self.nr_present()
        record = self.core._game_record(self.game / 'dlss-nr') if present else {'files': {}}
        allowed_root = self.game.parents[2] if self.game.name.casefold() == 'win64' and self.game.parent.name.casefold() == 'binaries' else self.game
        paths = []
        targets = []
        for name, entry in record['files'].items():
            if not entry.get('placed'):
                continue
            targets.append(Path(self.core._game_target(self.profile, name, entry)))
        if present:
            # Removing FG can move NR back to a native plugin directory. Capture candidate
            # outputs before changing anything, including files that do not exist yet.
            for discover in ('xess_libraries', 'ffx_libraries'):
                finder = getattr(self.core, discover, None)
                for library in finder(self.game_exe) if finder else []:
                    library = Path(library)
                    original = library.stem + '_nr_orig.dll'
                    targets.extend((library, library.with_name(original),
                                    library.with_name('nr-xess.txt'), library.with_name('nr-xess.log')))
        for target in targets:
            self.u.no_links(target, recursive=False)
            target = target.resolve()
            if not target.is_relative_to(allowed_root) or target.is_relative_to(self.root):
                raise ValueError('Um arquivo NR está fora da pasta permitida do jogo; operação cancelada.')
            if any(target == self.game / n or target.is_relative_to(self.game / n) for n in self.u.GAME_SCOPE):
                continue
            self.u.no_links(target, recursive=False)
            paths.append(target)
        if len(paths) > 128:
            raise ValueError('Quantidade inesperada de arquivos externos do NR.')
        return sorted(set(paths))

    def _rollback(self, transaction_path):
        tx = copy.copy(self.item)
        tx.state_path = Path(transaction_path)
        if not tx.state_path.resolve().is_relative_to(self.root / 'component-transactions'):
            raise ValueError('Caminho de recuperação inválido.')
        tx.restore_shared_work = True
        state = tx.read_state()
        for external in state.get('external_nr_files', []):
            target = Path(external['target'])
            allowed_root = self.game.parents[2] if self.game.name.casefold() == 'win64' and self.game.parent.name.casefold() == 'binaries' else self.game
            if not target.resolve().is_relative_to(allowed_root) or target.resolve().is_relative_to(self.root):
                raise ValueError('Alvo de recuperação fora do jogo.')
            self.u.no_links(target, recursive=False)
            source = Path(state['backup']) / 'external' / external['file']
            if source.resolve().parent != (Path(state['backup']) / 'external').resolve():
                raise ValueError('Backup externo inválido.')
            if external['before'] is not None and self.u.file_map(source) != external['before']:
                raise ValueError('Backup externo corrompido; recuperação cancelada.')
        tx.restore(force=True)
        for external in state.get('external_nr_files', []):
            target = Path(external['target'])
            if target.exists():
                if not target.is_file():
                    raise ValueError('Arquivo externo substituído por uma pasta.')
                target.unlink()
            if external['before'] is not None:
                self.u.copy_path(Path(state['backup']) / 'external' / external['file'], target)

    @contextmanager
    def transaction(self, operation):
        self.guard()
        prior = self.persistent_state()
        tx = copy.copy(self.item)
        tx.state_path = self.root / 'component-transactions' / str(time.time_ns()) / 'state.json'
        tx.work_scope = self.u.WORK_SCOPE
        tx.restore_shared_work = True
        state = tx.snapshot()
        external_records = []
        for index, path in enumerate(self._nr_files_outside_scope()):
            before = self.u.file_map(path)
            name = f'{index}.bin'
            if before is not None:
                self.u.copy_path(path, Path(state['backup']) / 'external' / name)
            external_records.append({'target': str(path), 'file': name, 'before': before})
        state['external_nr_files'] = external_records
        self.u.atomic_json(tx.state_path, state)
        marker = {'status': 'installing', 'operation': operation, 'game': str(self.game_exe),
                  'nr': str(self.nr), 'transaction_manifest': str(tx.state_path), 'prior_state': prior,
                  'backup': state['backup']}
        self.u.atomic_json(self.state_path, marker)
        try:
            yield state['backup']
        except Exception as error:
            try:
                self._rollback(tx.state_path)
                if prior is None:
                    self.state_path.unlink(missing_ok=True)
                else:
                    self.u.atomic_json(self.state_path, prior)
            except Exception as recovery_error:
                marker.update(status='restore-failed', error=str(error), recovery_error=str(recovery_error))
                self.u.atomic_json(self.state_path, marker)
                raise RuntimeError(f'{error}; recuperação pendente: {recovery_error}') from error
            raise RuntimeError(f'{error}; estado anterior restaurado.') from error

    def recover(self):
        self.guard()
        state = self.persistent_state()
        if not state or state['status'] not in ('installing', 'restore-failed'):
            raise ValueError('Nenhuma recuperação pendente.')
        self._rollback(state['transaction_manifest'])
        if state.get('prior_state') is None:
            self.state_path.unlink(missing_ok=True)
        else:
            self.u.atomic_json(self.state_path, state['prior_state'])
        return {'ok': True, 'message': 'Operação interrompida desfeita; o estado anterior foi recuperado.'}

    def _installed_companions(self, state):
        # Older installations never received the optional AMD runtime. Do not require it,
        # adopt a third-party file, or remove it just because today's payload includes it.
        names = state.get('companions', self.u.LEGACY_COMPANIONS)
        if (not isinstance(names, (list, tuple)) or
                any(not isinstance(name, str) or name not in self.u.COMPANIONS for name in names) or
                len(set(names)) != len(names) or not set(self.u.LEGACY_COMPANIONS).issubset(names)):
            raise ValueError('Manifesto de bibliotecas FG inválido; arquivos preservados.')
        return tuple(names)

    def _record(self, backup, multiplier=None, enabled=None, companions=None):
        previous = self.read_state() or {}
        # A transaction marker may replace the visible state; keep its original ownership scope.
        original = previous.get('prior_state') or previous
        owned = tuple(companions) if companions is not None else self._installed_companions(original)
        # The caller supplies the FG options.
        state = {'schema_version': 2, 'component': 'framegen', 'status': 'installed',
                 'game': str(self.game_exe), 'nr': str(self.nr), 'backup': backup,
                 'multiplier': multiplier if multiplier is not None else previous.get('multiplier', 3),
                 'fg_enabled': enabled if enabled is not None else previous.get('fg_enabled', True),
                 'runtime_validated': False, 'companions': list(owned),
                 'records': [{'kind': 'game', 'name': name, 'after': self.u.file_map(self.game / name)}
                             for name in ('dxgi.dll', 'OptiScaler.ini')]}
        # NR maintenance keeps the native FG provenance and the backups in its history.
        for key in ('native_build', 'native_update_history', 'legacy_reference'):
            if key in original:
                state[key] = copy.deepcopy(original[key])
        self.u.atomic_json(self.state_path, state)

    def _validate_payload(self, *, allow_installed_nr=False):
        state = self.read_state()
        if not state or state['status'] != 'installed':
            raise ValueError('Frame Generation não está instalado neste jogo.')
        expected = next(e for e in state['records'] if e['kind'] == 'game' and e['name'] == 'dxgi.dll')['after']
        if self.u.file_map(self.game / 'dxgi.dll') != expected:
            raise ValueError('A DLL de FG foi alterada por outro programa.')
        has_nr = self.nr_present()
        for name in self._installed_companions(state):
            target = self.game / 'OptiScaler' / name
            if name == 'libxess.dll' and has_nr:
                if self.u.sha(target) != self.u.sha(self.nr / 'nr_xess.dll'):
                    # A new NR release legitimately differs from the installed proxy. Only
                    # NR maintenance may accept it, and only against its exact owned record.
                    record = self.core._game_record(self.game / 'dlss-nr') if allow_installed_nr else {}
                    entry = record.get('files', {}).get('libxess.dll', {})
                    recorded = (entry.get('placed') and
                                Path(self.core._game_target(self.profile, 'libxess.dll', entry)).resolve() == target.resolve() and
                                entry.get('sha256') == self.u.sha(target))
                    if not recorded:
                        raise ValueError('O proxy NR foi alterado; arquivos preservados.')
                target = target.with_name('libxess_nr_orig.dll')
            if self.u.sha(target) != self.u.sha(self.package / 'OptiScaler' / name):
                raise ValueError('Uma biblioteca de FG foi alterada; arquivos preservados.')
        return has_nr

    def preflight(self):
        self.guard()
        state = self.read_state()
        if state and state['status'] in ('installing', 'restore-failed'):
            raise ValueError('Há uma operação interrompida. Use Remover FG para recuperar o estado anterior.')
        if self.core.pe_architecture(self.game_exe) != 'x64' or self.core.anticheat(self.game_exe):
            raise UnsupportedGame('FG automático requer jogo x64 compatível, sem anti-cheat detectado.')
        required = {'ffxCreateContext', 'ffxDestroyContext', 'ffxConfigure', 'ffxQuery', 'ffxDispatch'}
        inputs = [p for p in self.core.ffx_libraries(self.game_exe)
                  if not p.is_relative_to(self.game / 'OptiScaler') and required.issubset(set(self.core.pe_exports(p) or []))]
        if not inputs:
            raise UnsupportedGame('Não foi encontrada entrada FidelityFX API compatível com FSR 3.1.')
        for path in (self.u.optiscaler_payload(self.root, self.package), *self.u.companion_payloads(self.root, self.package)):
            self.u.no_links(path, recursive=False)
            if not path.is_file() or self.core.pe_architecture(path) != 'x64':
                raise ValueError('Componente FG ausente ou incompatível: ' + str(path))
        present = self.nr_present()
        if state and state['status'] == 'installed':
            self._validate_payload()
            return {'ok': True, 'nr_present': present, 'message': 'Frame Generation já instalado. NR é gerenciado separadamente no Setup.'}
        for name in ('dxgi.dll', 'OptiScaler.ini'):
            if (self.game / name).exists():
                raise ValueError('Outro módulo ocupa ' + name + '; seus arquivos foram preservados.')
        folder = self.game / 'OptiScaler'
        if folder.exists():
            self.u.no_links(folder)
            if not state or state['status'] != 'restored' or any(p.name not in ('nr-xess.log', 'nr-xess.txt') or not p.is_file() for p in folder.iterdir()):
                raise ValueError('Pasta OptiScaler de outra instalação foi preservada.')
        return {'ok': True, 'nr_present': present, 'compatibility': 'experimental',
                'message': 'Entrada FG compatível encontrada. NR é opcional e não será instalado se estiver ausente.'}

    def install(self, multiplier=3, enabled=True):
        result = self.preflight()
        if (self.read_state() or {}).get('status') == 'installed':
            raise ValueError('FG já instalado. Use Salvar opções FG.')
        has_nr = result['nr_present']
        trigger = self.nr / 'work/nr_trigger'
        trigger_before = trigger.read_bytes() if trigger.exists() else None
        with self.transaction('fg-install') as backup:
            if has_nr:
                self._require(self.core.uninstall(self.profile), 'Preparar encadeamento do NR existente')
            shutil.copy2(self.u.optiscaler_payload(self.root, self.package), self.game / 'dxgi.dll')
            (self.game / 'OptiScaler.ini').write_text(self.u.render_ini((self.package / 'OptiScaler.ini').read_text(encoding='utf-8-sig'), multiplier, enabled), encoding='utf-8')
            folder = self.game / 'OptiScaler'; folder.mkdir(exist_ok=True)
            for name in self.u.COMPANIONS:
                self.u.copy_path(self.package / 'OptiScaler' / name, folder / name)
            if has_nr:
                self._require(self.core.install(self._native_profile(xess=True)), 'Reencadear NR existente')
                if trigger_before is None:
                    trigger.unlink(missing_ok=True)
                else:
                    trigger.write_bytes(trigger_before)
            self._record(backup, multiplier, enabled, companions=self.u.COMPANIONS)
        return {'ok': True, 'message': 'Frame Generation instalado. ' + ('NR existente preservado e reencadeado.' if has_nr else 'NR não foi instalado nem ativado.')}

    def restore(self):
        state = self.read_state()
        if state and state['status'] in ('installing', 'restore-failed'):
            return self.recover()
        self.guard()
        has_nr = self._validate_payload()
        companions = self._installed_companions(state)
        trigger = self.nr / 'work/nr_trigger'
        trigger_before = trigger.read_bytes() if trigger.exists() else None
        with self.transaction('fg-remove') as backup:
            if has_nr:
                self._require(self.core.uninstall(self.profile), 'Desencadear NR existente')
            for name in companions:
                self.u.scoped_remove(self.game / 'OptiScaler', name, self.u.COMPANIONS)
            folder = self.game / 'OptiScaler'
            if not any(folder.iterdir()):
                folder.rmdir()
            for name in ('dxgi.dll', 'OptiScaler.ini'):
                self.u.scoped_remove(self.game, name, self.u.GAME_SCOPE)
            if has_nr:
                self._require(self.core.install(self._native_profile(xess=False)), 'Preservar NR sem FG')
                if trigger_before is None:
                    trigger.unlink(missing_ok=True)
                else:
                    trigger.write_bytes(trigger_before)
            self.u.atomic_json(self.state_path, {'component': 'framegen', 'status': 'restored',
                'game': str(self.game_exe), 'nr': str(self.nr), 'backup': backup})
        return {'ok': True, 'message': 'Somente Frame Generation removido. ' + ('NR preservado.' if has_nr else 'Nenhum NR foi instalado.')}

    def nr_action(self, action, callback):
        self.guard()
        self._validate_payload(allow_installed_nr=True)
        previous = self.read_state()
        fg_before = {name: self.u.file_map(self.game / name) for name in ('dxgi.dll', 'OptiScaler.ini')}
        with self.transaction('nr-' + action) as backup:
            result = self._require(callback(self._native_profile(xess=True)), 'Operação NR')
            if any(self.u.file_map(self.game / name) != value for name, value in fg_before.items()):
                raise ValueError('A operação NR alterou o FG; recuperação necessária.')
            self._record(backup, previous.get('multiplier', 3), previous.get('fg_enabled', True))
        return result
