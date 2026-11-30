from pathlib import Path

from vbconnection_rag.connectors.automation_report import classify_execution
from vbconnection_rag.connectors.confluence import ConfluenceImporter, RemotePage
from vbconnection_rag.connectors.jira import summarize_issue
from vbconnection_rag.connectors.openapi import summarize_openapi
from vbconnection_rag.connectors.postman import summarize_collection


class FakeConfluence:
    def discover(self, root_id: str) -> list[RemotePage]:
        assert root_id == "1"
        return [
            RemotePage(
                page_id="10",
                title="Página sintética",
                version="3",
                html=(
                    "<h1>Titulo</h1><p>Texto</p>"
                    "<table><tr><th>Campo</th><th>Obrigatório</th></tr>"
                    "<tr><td>codigo</td><td>sim</td></tr></table>"
                    '<ac:structured-macro ac:name="info"></ac:structured-macro>'
                    '<img src="figura.png" />'
                    '<p><a href="/wiki/spaces/VA/pages/99">ausente</a></p>'
                ),
                children=[],
            )
        ]

    def download(self, href: str) -> bytes:
        assert href == "figura.png"
        return b"png-sintetico"


def test_confluence_export_is_blocked_on_public_policy(tmp_path: Path) -> None:
    importer = ConfluenceImporter(FakeConfluence(), allow_corporate_export=False)
    report = importer.migrate("1", tmp_path / "out")
    assert report.discovered == 1
    assert report.migrated == 0
    assert report.blocked_reason
    assert not (tmp_path / "out").exists()


def test_confluence_synthetic_migration_preserves_table_and_image(tmp_path: Path) -> None:
    output = tmp_path / "out"
    importer = ConfluenceImporter(FakeConfluence(), allow_corporate_export=True)
    report = importer.migrate("1", output)
    assert report.migrated == 1
    assert report.tables == 1
    assert report.images_expected == 1
    assert report.images_migrated == 1
    assert report.unsupported_macros == ["10:info"]
    assert report.broken_links
    markdown = (output / "10.md").read_text(encoding="utf-8")
    assert "| Campo | Obrigatório |" in markdown
    assert "| codigo | sim |" in markdown
    image = next((output / "assets").iterdir())
    assert image.read_bytes() == b"png-sintetico"
    again = importer.migrate("1", output)
    assert again.unchanged == 1


def test_postman_openapi_jira_and_automation(tmp_path: Path) -> None:
    collection = {
        "item": [
            {
                "name": "Criar",
                "request": {
                    "method": "POST",
                    "url": "https://example.test/v1/contracts?token=segredo",
                    "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "segredo"}]},
                },
            }
        ]
    }
    summary = summarize_collection(collection)
    assert summary[0]["method"] == "POST"
    assert "segredo" not in summary[0]["url"]
    assert summary[0]["auth_type"] == "bearer"

    spec = tmp_path / "api.yaml"
    spec.write_text(
        "paths:\n  /synthetic/v1/contracts:\n    post:\n      operationId: createSynthetic\n"
        "      responses:\n        '201':\n          description: criado\n",
        encoding="utf-8",
    )
    endpoints = summarize_openapi(spec)
    assert endpoints[0]["path"] == "/synthetic/v1/contracts"
    assert endpoints[0]["status_codes"] == ["201"]

    issue = summarize_issue(
        {"key": "VA-1", "fields": {"summary": "email ana@example.com", "status": {"name": "Aberto"}}}
    )
    assert "ana@example.com" not in issue["summary"]

    report = tmp_path / "report.json"
    report.write_text(
        '{"tests":[{"id":"TC-1","outcome":"passed","uses_mock":true,"real_environment":false}]}',
        encoding="utf-8",
    )
    classified = classify_execution(report)
    assert classified[0]["evidence_level"] == "mock"
