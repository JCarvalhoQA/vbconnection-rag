from __future__ import annotations


def on_page_markdown(markdown: str, page, config, files) -> str:
    del config, files
    meta = page.meta or {}
    if "id" not in meta:
        return markdown
    review = meta.get("last_review") or "não informada"
    banner = (
        f"> **{meta['id']}** · status `{meta.get('status', 'draft')}` · "
        f"validação `{meta.get('validation_status', 'not_validated')}` · "
        f"classificação `{meta.get('classification', 'public')}` · "
        f"revisão {review} · origem `{meta.get('source_type', 'manual')}`\n>\n"
        "> Documento versionado. Aprovação editorial não comprova comportamento em homologação.\n\n"
    )
    return banner + markdown
