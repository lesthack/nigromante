import io
import os
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def generate(tmp_path, chapters, siteurl="", config="publishconf.py", content_dir="chapters", static_files=None):
    content = tmp_path / "content"
    chapter_dir = content / content_dir
    chapter_dir.mkdir(parents=True)
    for filename, text in chapters.items():
        (chapter_dir / filename).write_text(text, encoding="utf-8")
    for filename, data in (static_files or {}).items():
        static_file = content / filename
        static_file.parent.mkdir(parents=True, exist_ok=True)
        static_file.write_bytes(data)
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


def story(title, slug, date, status="published"):
    return (
        f"Title: {title}\nDate: {date}\nSlug: {slug}\n"
        f"Status: {status}\n\nTexto de {title}.\n"
    )


def test_stories_catalog_and_production_drafts(tmp_path):
    result, output = generate(tmp_path, {
        "antiguo.md": story("Antiguo", "antiguo", "2026-01-01"),
        "reciente.md": story("Reciente", "reciente", "2026-02-01"),
        "draft.md": story("Secreto", "secreto", "2026-03-01", "draft"),
    }, "https://example.org/antologia", "publishrelatosconf.py", "relatos")
    assert result.returncode == 0, result.stdout + result.stderr
    index = (output / "index.html").read_text(encoding="utf-8")
    assert index.index("Reciente") < index.index("Antiguo")
    assert "Secreto" not in index
    assert 'href="https://example.org/antologia/relatos/reciente/"' in index
    article = (output / "relatos/reciente/index.html").read_text(encoding="utf-8")
    assert "Texto de Reciente." in article
    assert "Capítulo" not in article
    assert not (output / "borradores/secreto/index.html").exists()
    assert all(
        "Texto de Secreto." not in path.read_text(encoding="utf-8")
        for path in output.rglob("*.html")
    )


def test_stories_draft_preview_and_empty_catalog(tmp_path):
    result, output = generate(tmp_path, {
        "draft.md": story("Secreto", "secreto", "2026-01-01", "draft"),
    }, config="relatosconf.py", content_dir="relatos")
    assert result.returncode == 0, result.stdout + result.stderr
    preview = (output / "borradores/secreto/index.html").read_text(encoding="utf-8")
    assert "Texto de Secreto." in preview
    assert "Borrador" in preview
    index = (output / "index.html").read_text(encoding="utf-8")
    assert "Aún no hay relatos publicados" in index
    assert "Secreto" not in index


@pytest.mark.parametrize("config,content_dir", [
    ("publishrelatosconf.py", "relatos"),
    ("publishconf.py", "chapters"),
])
def test_single_line_breaks_are_kept(tmp_path, config, content_dir):
    text = (
        "Title: Saltos\nDate: 2026-01-01\nSlug: saltos\nOrden: 1\n"
        "Status: published\n\n"
        "Terminó la frase.\n—Empieza el diálogo —dijo.\n\nOtro párrafo.\n"
    )
    result, output = generate(tmp_path, {"saltos.md": text}, config=config, content_dir=content_dir)
    assert result.returncode == 0, result.stdout + result.stderr
    folder = "relatos" if content_dir == "relatos" else "capitulos"
    html = (output / folder / "saltos/index.html").read_text(encoding="utf-8")
    assert "<p>Terminó la frase.<br>\n—Empieza el diálogo —dijo.</p>" in html
    assert "<p>Otro párrafo.</p>" in html


@pytest.mark.parametrize("extension", ["mp3", "m4a", "mp4", "ogg", "wav", "opus"])
def test_story_audio_is_optional_and_copied(tmp_path, extension):
    audio_path = f"audio/relato.{extension}"
    with_audio = (
        f"Title: Con audio\nDate: 2026-01-01\nSlug: con-audio\n"
        f"Audio: {audio_path}\nStatus: published\n\nTexto.\n"
    )
    result, output = generate(
        tmp_path,
        {"audio.md": with_audio, "texto.md": story("Solo texto", "texto", "2026-01-02")},
        "https://example.org/antologia",
        "publishrelatosconf.py",
        "relatos",
        {audio_path: b"audio de prueba"},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    page = (output / "relatos/con-audio/index.html").read_text(encoding="utf-8")
    assert '<audio controls preload="none"' in page
    assert f'src="https://example.org/antologia/{audio_path}"' in page
    assert f'href="https://example.org/antologia/{audio_path}"' in page
    assert "autoplay" not in page
    assert (output / audio_path).read_bytes() == b"audio de prueba"
    assert "<audio" not in (output / "relatos/texto/index.html").read_text(encoding="utf-8")


class MetaParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metadata = {}

    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            attrs = dict(attrs)
            key = attrs.get("property") or attrs.get("name")
            if key:
                self.metadata[key] = attrs.get("content")


def social_metadata(path):
    parser = MetaParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.metadata


def test_stories_social_metadata_uses_banner_and_fallback(tmp_path):
    banner_story = (
        'Title: El "faro" & la noche\nDate: 2026-02-01\nSlug: faro\n'
        'Subtitulo: Una luz & "una sombra"\nBanner: images/faro.jpg\n'
        'Status: published\n\nUn relato.\n'
    )
    result, output = generate(tmp_path, {
        "banner.md": banner_story,
        "fallback.md": story("Sin imagen", "sin-imagen", "2026-01-01"),
    }, "https://example.org/antologia", "publishrelatosconf.py", "relatos")
    assert result.returncode == 0, result.stdout + result.stderr
    base = "https://example.org/antologia"
    home = social_metadata(output / "index.html")
    article = social_metadata(output / "relatos/faro/index.html")
    fallback = social_metadata(output / "relatos/sin-imagen/index.html")

    assert home["og:type"] == "website"
    assert home["og:title"] == "Nigromante"
    assert home["twitter:title"] == "Nigromante"
    assert home["og:url"] == base + "/"
    assert home["og:image"] == base + "/images/main.jpeg"
    home_html = (output / "index.html").read_text(encoding="utf-8")
    assert 'class="collection-image"' not in home_html
    assert home["twitter:card"] == "summary_large_image"
    assert home["twitter:image"] == home["og:image"]
    assert article["og:type"] == "article"
    assert article["og:title"] == 'El "faro" & la noche — Jorge Hernández'
    assert article["twitter:title"] == article["og:title"]
    assert article["og:description"] == 'Una luz & "una sombra"'
    assert article["og:url"] == base + "/relatos/faro/"
    assert article["og:image"] == base + "/images/faro.jpg"
    assert article["twitter:image"] == article["og:image"]
    assert fallback["og:image"] == home["og:image"]
    assert fallback["og:description"] == home["og:description"]


@pytest.mark.parametrize("config,content_dir", [
    ("publishrelatosconf.py", "relatos"),
    ("publishconf.py", "chapters"),
])
@pytest.mark.parametrize("extension,format_name", [
    ("jpg", "JPEG"), ("png", "PNG"), ("webp", "WEBP"),
])
def test_images_are_optimized_from_original_on_each_build(tmp_path, config, content_dir, extension, format_name):
    buffer = io.BytesIO()
    Image.new("RGB", (2400, 1200), (37, 100, 180)).save(buffer, format=format_name)
    original = buffer.getvalue()
    filename = f"images/portada.{extension}"
    result, output = generate(
        tmp_path, {}, config=config, content_dir=content_dir, static_files={filename: original},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    source = tmp_path / "content" / filename
    destination = output / filename
    assert source.read_bytes() == original
    with Image.open(destination) as image:
        assert image.size == (2000, 1000)
        assert image.format == format_name
    first_build = destination.read_bytes()
    result = subprocess.run(
        [sys.executable, "-m", "pelican", str(tmp_path / "content"),
         "-s", str(ROOT / config), "-o", str(output)],
        cwd=ROOT, text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert destination.read_bytes() == first_build
    assert source.read_bytes() == original


def test_unsupported_and_animated_images_are_unchanged(tmp_path):
    buffer = io.BytesIO()
    frames = [Image.new("RGB", (4, 4), color) for color in ("red", "blue")]
    frames[0].save(buffer, format="WEBP", save_all=True, append_images=frames[1:], duration=100)
    animated = buffer.getvalue()
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'
    result, output = generate(
        tmp_path, {}, config="publishrelatosconf.py", content_dir="relatos",
        static_files={"images/animado.webp": animated, "images/icono.svg": svg},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (output / "images/animado.webp").read_bytes() == animated
    assert (output / "images/icono.svg").read_bytes() == svg
