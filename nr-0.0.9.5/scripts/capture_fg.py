"""Control the isolated RIFE worker; capture never installs files into a game."""
from __future__ import annotations
import argparse,contextlib,ctypes,hashlib,json,msvcrt,os,secrets,subprocess,sys,time
from ctypes import wintypes
from pathlib import Path

def atomic(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');os.replace(tmp,path)
def root_check(root):
    root=Path(root).resolve()
    data=json.loads((root/'project.json').read_text(encoding='utf-8-sig'))
    active=Path(data['active_nr_path'])
    active=(active if active.is_absolute() else root/active).resolve()
    if active.parent!=root or not active.name.startswith('nr-') or not active.is_dir():raise ValueError('Cópia NR inválida.')
    return root
def runtime(root):
    folder=root/'capture-fg'
    manifest=json.loads((folder/'runtime-manifest.json').read_text(encoding='utf-8'))
    if set(manifest.get('sha256',{}))!={'nr-rife.exe','rife-v4.6/flownet.param','rife-v4.6/flownet.bin'}:
        raise ValueError('Manifesto RIFE incompleto ou inválido.')
    for rel,expected in manifest['sha256'].items():
        file=(folder/rel).resolve()
        if not file.is_relative_to(folder.resolve()) or file.is_symlink():raise ValueError('Caminho do runtime inválido.')
        with file.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        if actual!=expected:raise ValueError('Integridade do RIFE divergente: '+rel)
    return folder
def process_identity(pid):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    kernel.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)]
    kernel.GetProcessTimes.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    h=kernel.OpenProcess(0x1000,False,int(pid))
    if not h:return None
    try:
        buf=ctypes.create_unicode_buffer(32768);size=wintypes.DWORD(len(buf))
        if not kernel.QueryFullProcessImageNameW(h,0,buf,ctypes.byref(size)):return None
        times=[wintypes.FILETIME() for _ in range(4)]
        if not kernel.GetProcessTimes(h,*[ctypes.byref(t) for t in times]):return None
        created=(times[0].dwHighDateTime<<32)|times[0].dwLowDateTime
        return {'path':str(Path(buf.value).resolve()),'created':created}
    finally:kernel.CloseHandle(h)
def read_state(root):
    p=root/'capture-fg/work/session.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
def alive(root,state):
    if not state:return False
    identity=process_identity(state['pid'])
    return bool(identity and identity==state.get('identity') and Path(identity['path'])==root/'capture-fg/nr-rife.exe')
@contextlib.contextmanager
def lock(root):
    p=root/'capture-fg/work/control.lock';p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a+b') as f:
        if f.tell()==0:f.write(b'0');f.flush()
        f.seek(0)
        try:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        except OSError as e:raise ValueError('Outra ação de captura está em andamento.') from e
        try:yield
        finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
def status(root):
    state=read_state(root)
    if not state:return {'state':'idle','is_alive':False}
    p=Path(state['status_file'])
    if p.parent!=root/'capture-fg/work':raise ValueError('Caminho de status inválido.')
    try:value=json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'state':'starting'}
    except (OSError,ValueError):value={'state':'starting'}
    running=alive(root,state)
    if not running and value.get('state') in ('starting','running','paused'):
        value={'state':'error','message':'O processo RIFE encerrou. Consulte o log da sessão.'}
    return {**value,'is_alive':running,'source_game':state['game'],'mode_requested':state['mode'],
            'log':state['log'],'status_file':state['status_file']}
def start(root,game,width,fps,mode):
    if width not in (0,640,960,1280) or fps not in (20,30,40,60):raise ValueError('Resolução/taxa de captura inválidas.')
    game=Path(game).resolve()
    if not game.is_file() or game.suffix.lower()!='.exe':raise ValueError('Selecione o executável do jogo no Setup.')
    if alive(root,read_state(root)):raise ValueError('Uma captura já está ativa. Pare antes de iniciar outra.')
    folder=runtime(root);token=secrets.token_hex(16);work=folder/'work';work.mkdir(exist_ok=True)
    report=work/(token+'.json');log=work/(token+'.log')
    cmd=[str(folder/'nr-rife.exe'),'--exe',str(game),'--model',str(folder/'rife-v4.6'),
         '--width',str(width),'--fps',str(fps),'--session',token,'--status',str(report)]
    if mode=='preview':cmd+=['--capture-only']
    elif mode=='benchmark':cmd+=['--benchmark','8']
    elif mode!='start':raise ValueError('Modo de captura inválido.')
    with log.open('wb') as stream:
        process=subprocess.Popen(cmd,cwd=folder,stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,
                                 creationflags=subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP)
    identity=process_identity(process.pid)
    state={'pid':process.pid,'identity':identity,'session':token,'game':str(game),'mode':mode,
           'width':width,'fps':fps,'status_file':str(report),'log':str(log)}
    atomic(work/'session.json',state)
    return status(root)
def stop(root):
    state=read_state(root)
    if not alive(root,state):return status(root)
    token=state['session']
    if len(token)!=32 or any(c not in '0123456789abcdef' for c in token):raise ValueError('Sessão inválida.')
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenEventW.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.LPCWSTR];kernel.OpenEventW.restype=wintypes.HANDLE
    kernel.SetEvent.argtypes=[wintypes.HANDLE];kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    h=kernel.OpenEventW(2,False,'Local\\NR_RIFE_STOP_'+token)
    if not h:raise ValueError('O processo ainda está iniciando; tente parar novamente em alguns segundos.')
    try:
        if not kernel.SetEvent(h):raise ctypes.WinError(ctypes.get_last_error())
    finally:kernel.CloseHandle(h)
    return {'state':'stopping','is_alive':True}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('start','preview','benchmark','status','stop'))
    p.add_argument('--root',type=Path,required=True);p.add_argument('--game',default='');p.add_argument('--width',type=int,default=0);p.add_argument('--fps',type=int,default=30)
    args=p.parse_args()
    try:
        root=root_check(args.root)
        if args.action=='status':value=status(root)
        else:
            with lock(root):value=stop(root) if args.action=='stop' else start(root,args.game,args.width,args.fps,args.action)
        print(json.dumps({'ok':True,'capture':value},ensure_ascii=False));return 0
    except Exception as e:print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=False));return 1
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8');raise SystemExit(main())
