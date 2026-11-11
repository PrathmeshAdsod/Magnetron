"""Explicitly composed cloud SDK ports. Importing this module makes no cloud call."""
import hashlib
import json
import re
from urllib.parse import urlsplit

from .artifacts import canonical
from .ports import FirebaseIdentityVerifier
from .science_contracts import Identifier, ProjectId, ScientificContract
from pydantic import Field, model_validator


class CloudTarget(ScientificContract):
    gcp_project: str = Field(pattern=r"^[a-z][a-z0-9-]{4,61}[a-z0-9]$")
    region: str = Field(pattern=r"^[a-z]+-[a-z]+[0-9]$")
    queue: Identifier
    worker_url: str = Field(max_length=500)
    worker_service_account: str = Field(max_length=254)

    @model_validator(mode="after")
    def target(self):
        parts = urlsplit(self.worker_url)
        if parts.scheme != "https" or not parts.hostname or not parts.hostname.endswith(".run.app") or parts.username or parts.password or parts.query or parts.fragment or parts.port not in (None, 443):
            raise ValueError("Private worker needs an explicitly configured HTTPS Cloud Run URL")
        if not re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]@" + re.escape(self.gcp_project) + r"\.iam\.gserviceaccount\.com", self.worker_service_account):
            raise ValueError("Worker service account must belong to the explicit GCP project")
        return self


class DispatchEnvelope(ScientificContract):
    project_id: ProjectId
    operation_id: ProjectId
    principal_id: ProjectId
    delivery_id: ProjectId
    generation: int = Field(ge=1, le=100, strict=True)


class CloudTaskQueue:
    def __init__(self, client, target):
        self.client, self.target = client, CloudTarget.model_validate(target)

    def task_name(self, envelope):
        e = DispatchEnvelope.model_validate(envelope)
        suffix = hashlib.sha256(canonical(e.model_dump())).hexdigest()
        return f"projects/{self.target.gcp_project}/locations/{self.target.region}/queues/{self.target.queue}/tasks/m-{suffix}"

    def _request(self, envelope):
        return {"name": self.task_name(envelope), "http_request": {"http_method": "POST", "url": self.target.worker_url,
            "headers": {"Content-Type": "application/json"}, "body": canonical(envelope.model_dump()),
            "oidc_token": {"service_account_email": self.target.worker_service_account, "audience": self.target.worker_url}}}

    def enqueue(self, envelope):
        from google.api_core.exceptions import AlreadyExists
        task = self._request(envelope)
        parent = task["name"].rsplit("/tasks/", 1)[0]
        try:
            result = self.client.create_task(request={"parent": parent, "task": task}, retry=None, timeout=20)
            if result.name != task["name"]: raise ValueError("Unexpected task identity")
        except AlreadyExists:
            # Existing task body must match; deduplication alone is not authority.
            self.inspect(envelope)
        return task["name"]

    def inspect(self, envelope):
        from google.cloud import tasks_v2
        expected = self._request(envelope)
        result = self.client.get_task(request={"name": expected["name"], "response_view": tasks_v2.Task.View.FULL}, retry=None, timeout=20)
        request = result.http_request
        if result.name != expected["name"] or request.url != self.target.worker_url or request.body != canonical(envelope.model_dump()) or request.oidc_token.audience != self.target.worker_url or request.oidc_token.service_account_email != self.target.worker_service_account:
            raise ValueError("Existing remote task differs from canonical delivery")
        return result.name


class WorkerOIDCVerifier:
    def __init__(self, audience, service_account, verify_claims):
        if not audience.startswith("https://") or not callable(verify_claims): raise ValueError("Explicit worker verifier configuration required")
        self.audience, self.service_account, self.verify_claims = audience, service_account, verify_claims

    def verify(self, token):
        if not token or len(token) > 16000: raise ValueError("Invalid worker identity")
        claims = self.verify_claims(token, audience=self.audience)
        if claims.get("aud") != self.audience or claims.get("iss") not in {"https://accounts.google.com", "accounts.google.com"} or claims.get("email") != self.service_account or claims.get("email_verified") is not True or not claims.get("sub"):
            raise ValueError("Worker identity does not match the configured dispatcher")
        return claims["sub"]


def firebase_verifier(project_id, credential):
    """Explicit credential/app only. Caller owns scoped activation authorization."""
    import firebase_admin
    from firebase_admin import auth
    from .db import uid
    if credential is None: raise ValueError("Explicit managed Firebase credential is required")
    app = firebase_admin.initialize_app(credential, {"projectId": project_id}, name="magnetron-" + uid())
    return FirebaseIdentityVerifier(project_id, lambda token, **kw: auth.verify_id_token(token, app=app, **kw))


class R2Artifacts:
    """Bounded content-addressed port; no bucket/public-policy mutation or deletion."""
    def __init__(self, client, *, account_id, bucket, maximum_bytes=16_000_000):
        if not re.fullmatch(r"[a-f0-9]{32}", account_id) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]", bucket):
            raise ValueError("Explicit R2 account and private bucket are required")
        expected = f"https://{account_id}.r2.cloudflarestorage.com"
        if client.meta.endpoint_url.rstrip("/") != expected: raise ValueError("R2 client points to a different account/endpoint")
        if type(maximum_bytes) is not int or not 1 <= maximum_bytes <= 64_000_000: raise ValueError("Invalid artifact byte cap")
        self.client, self.bucket, self.maximum_bytes = client, bucket, maximum_bytes

    def _scope(self, project_id, key, checksum):
        if not re.fullmatch(r"[A-Za-z0-9]{1,64}", project_id) or not re.fullmatch(r"[a-f0-9]{64}", checksum) or key not in {f"{project_id}/{checksum}.json", f"{project_id}/{checksum}.bin"}:
            raise ValueError("Artifact scope/digest mismatch")

    def put_bytes(self, project_id, data, media_type="application/octet-stream"):
        from botocore.exceptions import ClientError
        if not isinstance(data, bytes) or not 0 < len(data) <= self.maximum_bytes or not re.fullmatch(r"[a-z0-9.+-]+/[a-z0-9.+-]+", media_type):
            raise ValueError("Artifact payload exceeds its supported contract")
        checksum = hashlib.sha256(data).hexdigest()
        key = f"{project_id}/{checksum}.{'json' if media_type == 'application/json' else 'bin'}"
        self._scope(project_id, key, checksum)
        try:
            self.client.put_object(Bucket=self.bucket, Key=key, Body=data, ContentType=media_type,
                Metadata={"sha256": checksum}, IfNoneMatch="*")
        except ClientError as error:
            if error.response.get("Error", {}).get("Code") not in {"PreconditionFailed", "412"}: raise
            if self.read_bytes(project_id, key, checksum) != data: raise ValueError("Immutable artifact conflict")
        return key, checksum

    def put(self, project_id, value):
        return self.put_bytes(project_id, canonical(value), "application/json")

    def read_bytes(self, project_id, key, expected_digest):
        self._scope(project_id, key, expected_digest)
        response = self.client.get_object(Bucket=self.bucket, Key=key)
        body = response["Body"]
        try:
            if not 0 < response.get("ContentLength", 0) <= self.maximum_bytes: raise ValueError("Artifact size is unavailable or exceeds policy")
            data = body.read(self.maximum_bytes + 1)
        finally:
            body.close()
        if len(data) != response["ContentLength"] or hashlib.sha256(data).hexdigest() != expected_digest:
            raise ValueError("Artifact bytes are missing, oversized or corrupt")
        return data

    def read(self, project_id, key, expected_digest):
        return json.loads(self.read_bytes(project_id, key, expected_digest))

    def presign(self, project_id, key, expected_digest, ttl=60):
        self._scope(project_id, key, expected_digest)
        if type(ttl) is not int or not 10 <= ttl <= 300: raise ValueError("Export URL TTL is outside policy")
        # Caller must recheck current membership, rights and release eligibility.
        return self.client.generate_presigned_url("get_object", Params={"Bucket": self.bucket, "Key": key}, ExpiresIn=ttl)


def r2_client(account_id, access_key_id, secret_access_key):
    import boto3
    from botocore.config import Config
    if not re.fullmatch(r"[a-f0-9]{32}", account_id) or not access_key_id or not secret_access_key:
        raise ValueError("Explicit account-scoped managed R2 credentials are required")
    return boto3.client("s3", endpoint_url=f"https://{account_id}.r2.cloudflarestorage.com", region_name="auto",
        aws_access_key_id=access_key_id, aws_secret_access_key=secret_access_key,
        config=Config(signature_version="s3v4", retries={"total_max_attempts": 1}, connect_timeout=5, read_timeout=30))
