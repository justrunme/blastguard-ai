"""Unit tests for the Streamlit index.html SEO patcher."""
from pathlib import Path

from scripts.patch_streamlit_seo import TITLE, DESCRIPTION, patch

FIXTURE = """<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>Streamlit</title>
    <script>window.prerenderReady = false</script>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
  </body>
</html>
"""


def test_patch_injects_title_meta_and_noscript():
    out = patch(FIXTURE)
    assert f"<title>{TITLE}</title>" in out
    assert f'property="og:title" content="{TITLE}"' in out
    assert f'name="twitter:title" content="{TITLE}"' in out
    assert f'name="description" content="{DESCRIPTION}"' in out
    assert "devpost.com/software/blastguard-ai-ai-that-can-refuse-with-proof" in out
    assert "justrunme.com/cases/blastguard/" in out
    assert "github.com/justrunme/blastguard-ai" in out
    assert "Nebius x NVIDIA hackathon" in out
    assert "Andrey Lesnikov" in out
    assert "portfolio" not in out.lower()
    assert out.count("<title>") == 1
    assert out.count("<noscript>") == 1


def test_patch_is_idempotent():
    once = patch(FIXTURE)
    twice = patch(once)
    assert once == twice


def test_patch_real_streamlit_index_if_installed():
    import streamlit

    path = Path(streamlit.__file__).resolve().parent / "static" / "index.html"
    out = patch(path.read_text(encoding="utf-8"))
    assert TITLE in out
    assert "devpost.com/software/blastguard-ai" in out
