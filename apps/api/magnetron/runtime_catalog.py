"""Trusted fixture registrations, outside SKILL.md; no runtime promotion API."""
import hashlib
from pathlib import Path

from .runtime_contracts import ExtensionDescriptor, RecipeStage, RuntimePolicy, RuntimeRecipe, SkillReview, SkillSelection
from .runtime_loader import RuntimeRegistry
from .science_contracts import VersionRef

# Manifest bytes are pinned after local instruction-only review. No efficacy is claimed.
_PINNED_REVIEWS = [{'package': {'id': 'requirement-to-data-contract',
              'version': '0.1.0',
              'digest': 'a4fdd681b9b7bda14c60f3a0f16c70a91ad76969ce74f5450633900856c43a09'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['interpretation'],
  'purposes': ['development']},
 {'package': {'id': 'context-evidence',
              'version': '0.1.0',
              'digest': 'db2bd1700117330ba553ead212c44e2c24e4b08b573199caee220bee23412425'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['context', 'research', 'production'],
  'purposes': ['development']},
 {'package': {'id': 'prompt-program-search',
              'version': '0.1.0',
              'digest': '95b4b4604787eb124b7cdbf8884802d133240a31a06bf8bf4f95f132cac16e7c'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['research'],
  'purposes': ['development']},
 {'package': {'id': 'evaluation-and-feedback-calibration',
              'version': '0.1.0',
              'digest': '158ce92227cbde3046a6abe8acbc00d21f990962051f8bf7b9db5898f21a0bff'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['evaluation', 'research'],
  'purposes': ['development']},
 {'package': {'id': 'production-assurance',
              'version': '0.1.0',
              'digest': 'ba910c82749afa2c7304f7b5a63f955c6e81ce3cb17f10e21b4bfaaada3aa39f'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['production'],
  'purposes': ['development']},
 {'package': {'id': 'dataset-improvement',
              'version': '0.1.0',
              'digest': '17df52a3a2a6bb451280fba36d15e9200bfba3543470d34f6060cefd0514c7bc'},
  'scope': 'shared_authored',
  'status': 'reviewed_fixture',
  'review_revision': 1,
  'families': ['Language & Reasoning',
               'Agents & Computer Use',
               'Images',
               'Video',
               'Audio & Speech',
               'Tables & Time Series',
               'Robotics & 3D'],
  'phases': ['improvement', 'research'],
  'purposes': ['development']}]
REVIEWS = tuple(SkillReview.model_validate(r) for r in _PINNED_REVIEWS)
EXTENSION = ExtensionDescriptor(ref=VersionRef(id="language-policy-fixture", version="2.0.0",
    digest=hashlib.sha256(Path(__file__).with_name("ports.py").read_bytes()).hexdigest()),
    handler="fixture_policy_v2", phases=("research", "production"))
DEFAULT_RUNTIME_POLICY = RuntimePolicy(allowed_extensions=(EXTENSION.ref,), allowed_purposes=("development",))


def _selection(skill_id, references=()):
    return SkillSelection(package=next(r.package for r in REVIEWS if r.package.id == skill_id), reference_ids=references)


def _recipe(mode):
    first = _selection("prompt-program-search", ("worksheet",)) if mode == "create" else _selection("dataset-improvement")
    return RuntimeRecipe(id="language-fixture-" + mode, version="1.0.0", family="Language & Reasoning", mode=mode, stages=(
        RecipeStage(phase="research", extension=EXTENSION.ref, skills=(first, _selection("context-evidence"))),
        RecipeStage(phase="production", extension=EXTENSION.ref, skills=(_selection("production-assurance", ("worksheet",)), _selection("context-evidence"))),
    ))

RECIPES = (_recipe("create"), _recipe("improve"))


def default_runtime_registry():
    return RuntimeRegistry(Path(__file__).with_name("runtime_packages"), REVIEWS, RECIPES, (EXTENSION,), DEFAULT_RUNTIME_POLICY)
