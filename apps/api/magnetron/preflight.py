"""Offline deployment guard. Does not deploy or inspect account credentials."""
import argparse
import json
from pathlib import Path
from pydantic import ValidationError
from .config import DeploymentProfile

def check_profile(value):
    try:
        profile = DeploymentProfile.model_validate(value)
        return {"production_ready": False, "valid_development_profile": True, "company_provenance": profile.company_provenance, "issues": ["Development composition only; production qualification remains incomplete"]}
    except ValidationError as error:
        return {"production_ready": False, "valid_development_profile": False, "issues": [item["msg"] for item in error.errors(include_input=False)]}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check an explicit deployment profile without external access")
    parser.add_argument("profile")
    args = parser.parse_args()
    result = check_profile(json.loads(Path(args.profile).read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["valid_development_profile"] else 1)
