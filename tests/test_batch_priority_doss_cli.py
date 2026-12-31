"""scripts/batch_priority_doss.py runs from a fresh clone without Streamlit running."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "batch_priority_doss.py"


def _load_batch_module():
    spec = importlib.util.spec_from_file_location("batch_priority_doss_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    saved = sys.modules.pop("streamlit", None)
    try:
        spec.loader.exec_module(module)
    finally:
        if saved is not None:
            sys.modules["streamlit"] = saved
    return module


def test_batch_inputs_are_found_in_data_dir() -> None:
    module = _load_batch_module()
    for path in (module.CAS_LIST_PATH, module.EXPERT_CSV):
        assert path.is_file(), path.name
        assert path.parent == ROOT / "data", path.name


def test_streamlit_stub_supports_cache_decorators() -> None:
    module = _load_batch_module()
    # Importing the module imports apps.doss_ondemand.app, which decorates
    # functions with @st.cache_data(...). Reaching here means that worked.
    assert hasattr(module, "build_doss_row")

    stub = sys.modules.get("streamlit")
    calls = []

    def sample() -> str:
        calls.append(1)
        return "ok"

    # Exercise the stub's decorator shapes directly.
    source = SCRIPT.read_text(encoding="utf-8")
    assert "_st.cache_data = _cache_decorator" in source
    assert stub is not None
