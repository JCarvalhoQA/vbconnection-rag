from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from vbconnection_rag.security.sanitize import sanitize


class _HTMLText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self._skip = False
        self._table_rows: list[list[str]] = []
        self._cell: list[str] | None = None
        self._in_table = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        name = tag.lower()
        if name in {"script", "style"}:
            self._skip = True
        elif name == "table":
            self._in_table = True
            self._table_rows = []
        elif name == "tr" and self._in_table:
            self._table_rows.append([])
        elif name in {"td", "th"} and self._in_table:
            self._cell = []
        elif name in {"h1", "h2", "h3"}:
            self.parts.append("\n" + "#" * int(name[1]) + " ")
        elif name == "img":
            source = dict(attrs).get("src") or "sem-nome"
            self.parts.append(f"\n![anexo]({source})\n")

    def handle_endtag(self, tag: str) -> None:
        name = tag.lower()
        if name in {"script", "style"}:
            self._skip = False
        elif name in {"td", "th"} and self._cell is not None and self._table_rows:
            self._table_rows[-1].append(" ".join("".join(self._cell).split()))
            self._cell = None
        elif name == "table":
            self.parts.append("\n" + _render_table(self._table_rows) + "\n")
            self._in_table = False
        elif name in {"p", "h1", "h2", "h3", "li"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._cell is not None:
            self._cell.append(data)
            return
        if data.strip() and not self._in_table:
            self.parts.append(data)


def _render_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    width = max(len(row) for row in rows)
    normalized = [row + [""] * (width - len(row)) for row in rows]
    header = "| " + " | ".join(normalized[0]) + " |"
    separator = "| " + " | ".join("---" for _ in range(width)) + " |"
    body = ["| " + " | ".join(row) + " |" for row in normalized[1:]]
    return "\n".join([header, separator, *body])


@dataclass
class MigrationReport:
    discovered: int = 0
    migrated: int = 0
    unchanged: int = 0
    errors: list[str] = field(default_factory=list)
    denied: list[str] = field(default_factory=list)
    images_expected: int = 0
    images_migrated: int = 0
    tables: int = 0
    broken_links: list[str] = field(default_factory=list)
    unsupported_macros: list[str] = field(default_factory=list)
    content_changes: list[str] = field(default_factory=list)
    blocked_reason: str | None = None


@dataclass
class RemotePage:
    page_id: str
    title: str
    version: str
    html: str
    children: list[str]


class ConfluenceClientProtocol:
    def discover(self, root_id: str) -> list[RemotePage]:
        raise NotImplementedError

    def download(self, href: str) -> bytes:
        raise NotImplementedError


class ConfluenceImporter:
    def __init__(self, client: ConfluenceClientProtocol, *, allow_corporate_export: bool) -> None:
        self.client = client
        self.allow_corporate_export = allow_corporate_export

    def migrate(self, root_id: str, output_dir: Path) -> MigrationReport:
        pages = self.client.discover(root_id)
        report = MigrationReport(discovered=len(pages))
        if not self.allow_corporate_export:
            report.blocked_reason = (
                "Exportação corporativa bloqueada. O repositório público só aceita corpus sintético."
            )
            report.denied = [page.page_id for page in pages]
            return report
        output_dir.mkdir(parents=True, exist_ok=True)
        assets = output_dir / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        known_ids = {page.page_id for page in pages}
        for page in pages:
            try:
                self._write_page(page, output_dir, assets, known_ids, report)
            except OSError as exc:
                report.errors.append(f"{page.page_id}: {exc}")
        return report

    def _write_page(
        self,
        page: RemotePage,
        output_dir: Path,
        assets: Path,
        known_ids: set[str],
        report: MigrationReport,
    ) -> None:
        macros = sorted(set(re.findall(r'ac:name="([^"]+)"', page.html)))
        report.unsupported_macros.extend(f"{page.page_id}:{name}" for name in macros)
        parser = _HTMLText()
        parser.feed(page.html)
        markdown = sanitize("".join(parser.parts))
        report.tables += len(re.findall(r"(?m)^\| ---", markdown))
        report.images_expected += markdown.count("![anexo]")
        markdown = self._save_images(markdown, assets, report)
        for linked in re.findall(r"/wiki/spaces/[^\"'\s<]+", page.html):
            found = re.search(r"/pages/(\d+)", linked)
            if found and found.group(1) not in known_ids:
                report.broken_links.append(f"{page.page_id}->{found.group(1)}")
        markdown = _rewrite_links(markdown, known_ids, page.page_id, report)
        destination = output_dir / f"{page.page_id}.md"
        header = (
            f"<!-- source_id: {page.page_id} source_version: {page.version} -->\n"
            f"# {page.title}\n\n"
        )
        content = header + markdown.strip() + "\n"
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if destination.exists() and f"source_version: {page.version}" in destination.read_text(
            encoding="utf-8"
        ):
            report.unchanged += 1
            return
        if destination.exists():
            report.content_changes.append(page.page_id)
        destination.write_text(content, encoding="utf-8")
        written = destination.read_text(encoding="utf-8")
        if hashlib.sha256(written.encode("utf-8")).hexdigest() != digest:
            report.errors.append(f"{page.page_id}: integridade do markdown falhou")
            return
        report.migrated += 1

    def _save_images(self, markdown: str, assets: Path, report: MigrationReport) -> str:
        def replace(match: re.Match[str]) -> str:
            href = match.group(1)
            if href.startswith("http"):
                report.broken_links.append(href)
                return match.group(0)
            data = self.client.download(href)
            digest = hashlib.sha256(data).hexdigest()
            filename = f"{digest[:16]}-{Path(href).name}"
            destination = assets / filename
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            if hashlib.sha256(destination.read_bytes()).hexdigest() != digest:
                raise OSError(f"hash divergente para {href}")
            report.images_migrated += 1
            return f"![anexo](assets/{filename})"

        return re.sub(r"!\[anexo\]\(([^)]+)\)", replace, markdown)


def _rewrite_links(
    markdown: str,
    known_ids: set[str],
    page_id: str,
    report: MigrationReport,
) -> str:
    def replace(match: re.Match[str]) -> str:
        target = match.group(1)
        found = re.search(r"/pages/(\d+)", target)
        if not found:
            return match.group(0)
        linked = found.group(1)
        if linked not in known_ids:
            report.broken_links.append(f"{page_id}->{linked}")
            return match.group(0)
        return f"]({linked}.md)"

    return re.sub(r"\]\((/wiki/spaces/[^)]+)\)", replace, markdown)
