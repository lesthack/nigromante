import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def generate(tmp_path, chapters, siteurl="", config="publishconf.py"):
    content = tmp_path / "content"
    chapter_dir = content / "chapters"
    chapter_dir.mkdir(parents=True)
    for filename, text in chapters.items():
        (chapter_dir / filename).write_text(text, encoding="utf-8")
    output = tmp_path / "output"
    result = subprocess.run(
        [sys.executable, "-m", "pelican", str(content), "-s", str(ROOT / config),
         "-o", str(output)],
        cwd=ROOT, env={**os.environ, "SITEURL": siteurl},
        text=True, capture_output=True,
    )
    return result, output


def chapter(title, slug, order, status="published"):
    return (
        f"Title: {title}\nDate: 2026-01-01\nSlug: {slug}\n"
        f"Orden: {order}\nStatus: {status}\n\nTexto de {title}.\n"
    )


def test_site_order_navigation_drafts_and_subpath(tmp_path):
    result, output = generate(tmp_path, {
        "a.md": chapter("Segundo", "segundo", 2),
        "b.md": chapter("Primero", "primero", 1),
        "draft.md": chapter("Secreto", "secreto", 3, "draft"),
    }, "https://example.org/novela")
    assert result.returncode == 0, result.stdout + result.stderr
    index = (output / "index.html").read_text()
    assert index.index("Primero") < index.index("Segundo")
    assert "Secreto" not in index
    assert 'href="https://example.org/novela/capitulos/primero/"' in index
    first = (output / "capitulos/primero/index.html").read_text()
    second = (output / "capitulos/segundo/index.html").read_text()
    assert "Texto de Primero." in first
    assert "capitulos/segundo/" in first
    assert "capitulos/primero/" in second
    assert "Secreto" not in second
    assert not (output / "borradores/secreto/index.html").exists()
    assert all(
        "Texto de Secreto." not in path.read_text(encoding="utf-8")
        for path in output.rglob("*.html")
    )
    assert (output / "theme/css/reader.css").exists()


@pytest.mark.parametrize("orders", [(1, 1), ("", 2), ("abc", 2), (0, 2)])
def test_invalid_orders_fail_build(tmp_path, orders):
    result, _ = generate(tmp_path, {
        "a.md": chapter("Uno", "uno", orders[0]),
        "b.md": chapter("Dos", "dos", orders[1]),
    })
    assert result.returncode != 0
    assert "Orden" in result.stdout + result.stderr


def test_empty_novel(tmp_path):
    result, output = generate(tmp_path, {})
    assert result.returncode == 0, result.stderr
    assert "Aún no hay capítulos publicados" in (output / "index.html").read_text()


def test_draft_preview_is_rendered_in_development(tmp_path):
    result, output = generate(tmp_path, {
        "draft.md": chapter("Secreto", "secreto", 1, "draft"),
    }, config="pelicanconf.py")
    assert result.returncode == 0, result.stdout + result.stderr
    preview = (output / "borradores/secreto/index.html").read_text()
    assert "Texto de Secreto." in preview
    assert "Borrador" in preview
    assert "Secreto" not in (output / "index.html").read_text()
