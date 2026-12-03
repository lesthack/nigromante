"""Ordena los capítulos publicados y prepara la navegación del lector."""

from pelican import signals


def prepare_chapters(generator):
    chapters = generator.articles
    orders = {}
    slugs = {}
    for chapter in chapters:
        raw_order = chapter.metadata.get("orden")
        try:
            order = int(raw_order)
            if order < 1:
                raise ValueError
        except (TypeError, ValueError):
            raise ValueError(
                f"{chapter.source_path}: 'Orden' debe ser un entero positivo"
            ) from None
        if order in orders:
            raise ValueError(
                f"Orden duplicado {order}: {orders[order]} y {chapter.source_path}"
            )
        if chapter.slug in slugs:
            raise ValueError(
                f"Slug duplicado {chapter.slug!r}: {slugs[chapter.slug]} y {chapter.source_path}"
            )
        orders[order] = chapter.source_path
        slugs[chapter.slug] = chapter.source_path
        chapter.chapter_order = order

    chapters.sort(key=lambda chapter: chapter.chapter_order)
    for index, chapter in enumerate(chapters):
        chapter.previous_chapter = chapters[index - 1] if index else None
        chapter.next_chapter = chapters[index + 1] if index + 1 < len(chapters) else None
    generator.context["novel_chapters"] = chapters


def register():
    signals.article_generator_finalized.connect(prepare_chapters)
