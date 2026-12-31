"""The Streamlit upload size limit must be configured."""

import tomllib
from pathlib import Path


def test_streamlit_upload_size_is_limited() -> None:
    config = Path(__file__).resolve().parents[1] / ".streamlit" / "config.toml"
    data = tomllib.loads(config.read_text(encoding="utf-8"))
    limit = data["server"]["maxUploadSize"]
    assert isinstance(limit, int)
    assert 0 < limit <= 25
