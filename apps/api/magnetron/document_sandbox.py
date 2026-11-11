"""Operator-only parser adapter. Reuses reviewed networkless container confinement."""
import json
from .local_sandbox import Sandbox,POLICY as SANDBOX_POLICY
from .document_policy import ROOT,environment
from .artifacts import digest


class DocumentSandbox(Sandbox):
    def __init__(self):
        env=environment()
        if env is None:raise RuntimeError('Reviewed document image/environment absent')
        self.docker=['docker','--context','desktop-linux']
        if self.control(['context','inspect','desktop-linux','--format','{{.Endpoints.docker.Host}}']).strip()!=b'npipe:////./pipe/dockerDesktopLinuxEngine':raise RuntimeError('Nonlocal Docker context denied')
        if self.control(['info','--format','{{.OSType}}']).strip()!=b'linux':raise RuntimeError('Linux engine unavailable')
        if env['sandbox_policy_digest']!=digest(SANDBOX_POLICY):raise RuntimeError('Sandbox policy changed')
        security=json.loads(self.control(['info','--format','{{json .SecurityOptions}}']))
        if 'name=seccomp,profile=builtin' not in security:raise RuntimeError('Built-in seccomp unavailable')
        actual=self.control(['image','inspect',env['image_id'],'--format','{{index .Config.Labels "io.magnetron.document-parser"}}']).decode().strip()
        if actual!=env['parser_digest']:raise RuntimeError('Parser image provenance mismatch')
        self.config={'images':{'media':env['image_id']}}
