from sqlalchemy import select
from .db import Membership, Principal, Project, context

class DomainError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message
        super().__init__(message)

def project_scope(session, principal_id, project_id, edit=False, owner=False, lock=False):
    principal = session.get(Principal, principal_id)
    if principal is None:
        raise DomainError(401, "Identity is not mapped")
    context(session, principal.account_id, principal_id)
    query = select(Project).join(Membership, Membership.project_id == Project.id).where(Project.id == project_id, Project.account_id == principal.account_id, Membership.principal_id == principal_id)
    project = session.scalar(query.with_for_update(of=Project) if lock else query)
    if project is None:
        raise DomainError(404, "Project not found")
    role = session.get(Membership, (project_id, principal_id)).role
    if (edit and role == "viewer") or (owner and role != "owner"):
        raise DomainError(403, "This project role cannot perform that action")
    return project
