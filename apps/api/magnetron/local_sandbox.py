"""Operator-only Docker adapter. Never imported by the web/API composition.

Containers reduce exposure; this is not a production hostile-code sandbox qualification.
"""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from .artifacts import digest

POLICY={'version':'local-container-v1','network':'none','user':'65534:65534','cpus':'1',
        'memory':'384m','pids':48,'wall_seconds':18,'code_wall_seconds':4,'code_output_bytes':65_536,'media_output_bytes':4_500_000,
        'max_attempts':2,'concurrency':1,'scope':'local_only_not_hostile_multitenant_qualified'}
ROOT=Path(__file__).resolve().parents[3]
CONFIG=ROOT/'config/local-evaluator.lock.json'
LABEL='io.magnetron.local-evaluation'


@contextmanager
def host_lock():
    path=ROOT/'.local/evaluator/worker.lock'; path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('a+b') as handle:
        handle.seek(0); handle.write(b'0'); handle.flush(); handle.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(handle.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try: yield
        finally:
            handle.seek(0)
            if os.name=='nt': msvcrt.locking(handle.fileno(),msvcrt.LK_UNLCK,1)
            else: fcntl.flock(handle,fcntl.LOCK_UN)


class Sandbox:
    def __init__(self):
        self.config=json.loads(CONFIG.read_text())
        self.docker=['docker','--context','desktop-linux']
        endpoint=self.control(['context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}']).strip()
        if endpoint!=b'npipe:////./pipe/dockerDesktopLinuxEngine': raise RuntimeError('Refusing a nonlocal/unreviewed Docker endpoint')
        if self.config['policy_digest']!=digest(POLICY): raise RuntimeError('Operator image/policy lock needs review')
        parser_digest=hashlib.sha256((ROOT/'infra/local/evaluator/inspect_media.py').read_bytes()).hexdigest()
        if self.config['parser_digest']!=parser_digest: raise RuntimeError('Parser changed; rebuild reviewed local image')
        image_parser=self.control(['image','inspect',self.config['images']['media'],'--format','{{index .Config.Labels "io.magnetron.parser"}}']).decode().strip()
        if image_parser!=parser_digest: raise RuntimeError('Media image/parser provenance mismatch')
        if self.control(['info','--format','{{.OSType}}']).strip()!=b'linux': raise RuntimeError('Linux engine unavailable')
        security=json.loads(self.control(['info','--format','{{json .SecurityOptions}}']))
        if 'name=seccomp,profile=builtin' not in security: raise RuntimeError('Reviewed built-in seccomp policy is unavailable')

    def control(self,args):
        result=subprocess.run(self.docker+args,capture_output=True,timeout=15)
        if result.returncode: raise RuntimeError('Local Docker control operation failed')
        return result.stdout

    def owned(self,name,token):
        result=subprocess.run(self.docker+['inspect',name],capture_output=True,timeout=10)
        if result.returncode: return None
        data=json.loads(result.stdout)[0]
        if data['Config']['Labels'].get(LABEL)!=token: raise RuntimeError('Container name is not owned by this job')
        return data

    def remove(self,name,token):
        if self.owned(name,token): self.control(['rm','-f',name])

    def run(self,job_id,cursor,files,stdin=b'',language=None,media_kind=None):
        if not job_id.isalnum() or type(cursor) is not int or not 0<=cursor<=4: raise ValueError('Invalid worker identity')
        token=digest([job_id,cursor]); name='magnetron-eval-'+token[:24]
        image=self.config['images'][language if language else 'media']
        if not image.startswith('sha256:') or len(image)!=71: raise RuntimeError('Immutable image ID required')
        # No implicit pulls; a locally reviewed image must already exist.
        if self.control(['image','inspect',image,'--format','{{.Id}}']).decode().strip()!=image: raise RuntimeError('Pinned image absent')
        self.remove(name,token)
        limit=POLICY['media_output_bytes'] if media_kind else POLICY['code_output_bytes']
        with tempfile.TemporaryDirectory(prefix='magnetron-eval-') as folder:
            folder=Path(folder)
            for path,raw in files.items():
                if '/' in path or '\\' in path or path.startswith('.') or len(path)>48: raise ValueError('Unsafe sandbox path')
                (folder/path).write_bytes(raw)
            args=['create','--name',name,'--label',f'{LABEL}={token}','--pull','never','--network','none',
                '--read-only','--user',POLICY['user'],'--cap-drop','ALL','--security-opt','no-new-privileges:true',
                '--memory',POLICY['memory'],'--memory-swap',POLICY['memory'],'--cpus',POLICY['cpus'],
                '--pids-limit',str(POLICY['pids']),'--ulimit','nofile=64:64','--ulimit','core=0:0',
                '--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16777216,mode=1777','--workdir','/tmp',
                '--log-driver','none','--mount',f'type=bind,source={folder},target=/input,readonly', '-i']
            if language=='python':
                args+=['--entrypoint','python',image,'-I','-B','-c',"import runpy,sys; sys.path.insert(0,'/input'); runpy.run_path('/input/main.py',run_name='__main__')"]
            elif language=='javascript': args+=['--entrypoint','node',image,'--max-old-space-size=96','/input/main.js']
            else: args += [image,media_kind]
            self.control(args)
            inspected=self.owned(name,token)
            host=inspected['HostConfig']
            if (host['NetworkMode']!='none' or not host['ReadonlyRootfs'] or inspected['Config']['User']!=POLICY['user']
                or host['Memory']!=384*1024*1024 or host['MemorySwap']!=384*1024*1024 or host['NanoCpus']!=1_000_000_000
                or host['PidsLimit']!=48 or host['CapDrop']!=['ALL'] or 'no-new-privileges:true' not in host['SecurityOpt']
                or host.get('Privileged') or len(inspected['Mounts'])!=1 or inspected['Mounts'][0]['Destination']!='/input' or inspected['Mounts'][0]['RW']):
                self.remove(name,token); raise RuntimeError('Runtime confinement did not match policy')
            started=time.monotonic(); output=bytearray(); errors=bytearray(); overflow=threading.Event()
            try: process=subprocess.Popen(self.docker+['start','-a','-i',name],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            except OSError:
                self.remove(name,token); raise
            def consume(stream,sink):
                while True:
                    chunk=stream.read(4096)
                    if not chunk: return
                    room=limit-len(sink)
                    if len(chunk)>room: overflow.set()
                    sink.extend(chunk[:max(0,room)])
            threads=[threading.Thread(target=consume,args=(process.stdout,output),daemon=True),threading.Thread(target=consume,args=(process.stderr,errors),daemon=True)]
            for thread in threads: thread.start()
            try:
                try: process.stdin.write(stdin); process.stdin.close()
                except BrokenPipeError: pass
                reason=None
                while process.poll() is None:
                    if overflow.is_set(): reason='output_limit'; break
                    if time.monotonic()-started>(POLICY['wall_seconds'] if media_kind else POLICY['code_wall_seconds']): reason='time_limit'; break
                    time.sleep(.025)
                if reason:
                    self.control(['kill',name]); process.wait(timeout=5)
                else: process.wait(timeout=5)
                for thread in threads: thread.join(timeout=3)
                final=self.owned(name,token)['State']
                if overflow.is_set(): reason='output_limit'
                if final.get('OOMKilled'): reason='memory_limit'
                if reason is None and final['ExitCode']!=0: reason='nonzero_exit'
                receipt={'image_id':image,'policy_digest':digest(POLICY),'container_id':inspected['Id'],
                    'elapsed_ms':round((time.monotonic()-started)*1000),'exit_code':final['ExitCode'],'reason':reason,
                    'stdout_digest':hashlib.sha256(output).hexdigest(),'stderr_digest':hashlib.sha256(errors).hexdigest(),
                    'stderr_bytes':len(errors),'policy':POLICY,'confinement':{k:host[k] for k in ('NetworkMode','ReadonlyRootfs','Memory','MemorySwap','NanoCpus','PidsLimit','CapDrop','SecurityOpt')}}
                return bytes(output),receipt
            finally:
                self.remove(name,token)
                if process.poll() is None: process.kill(); process.wait(timeout=5)
