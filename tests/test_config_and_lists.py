import csv
import io
import zipfile

import pytest

from gpcheck import lists
from gpcheck.config import CONDITIONS, CrawlConfig, parse_conditions


def test_parse_conditions_normalizes_and_keeps_order():
    conds = parse_conditions(" b, a ,,d")
    assert [c.name for c in conds] == ["B", "A", "D"]
    assert conds[0].gpc and not conds[1].gpc
    assert conds[2].banner == "accept"


def test_parse_conditions_rejects_unknown():
    with pytest.raises(ValueError, match="unknown condition"):
        parse_conditions("A,Z")


def test_conditions_cover_the_design():
    assert {(c.gpc, c.banner) for c in CONDITIONS.values()} == {
        (False, None), (True, None), (False, "reject"), (True, "accept")}


def test_crawl_config_chromium_from_env(monkeypatch):
    monkeypatch.setenv("GPCHECK_CHROMIUM", "/opt/chrome")
    assert CrawlConfig().chromium_path == "/opt/chrome"
    monkeypatch.delenv("GPCHECK_CHROMIUM")
    assert CrawlConfig().chromium_path is None


def _write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return path


def test_build_site_list_ranks_dedupes_and_truncates(tmp_path):
    tranco = _write_csv(tmp_path / "tranco.csv", ["rank", "domain"],
                        [[1, "google.com"], [5, "cnn.com"], [9, "nytimes.com"], [20, "bbc.co.uk"]])
    candidates = _write_csv(tmp_path / "cand.csv", ["site", "category"], [
        ["www.nytimes.com", "news"],
        ["CNN.com", "news "],
        ["edition.cnn.com", "news"],     # same registrable domain as cnn.com: dropped
        ["bbc.co.uk", "news"],
        ["not-ranked.example", "misc"],  # absent from Tranco: dropped
    ])
    assert lists.build_site_list(candidates, tranco, 10) == [
        (5, "cnn.com", "news"), (9, "www.nytimes.com", "news"), (20, "bbc.co.uk", "news")]
    assert lists.build_site_list(candidates, tranco, 2) == [
        (5, "cnn.com", "news"), (9, "www.nytimes.com", "news")]


def test_fetch_lists_writes_files_and_versions(tmp_path, monkeypatch):
    monkeypatch.setattr(lists, "_get", lambda url: url.encode())
    written = lists.fetch_lists(tmp_path / "lists")
    assert sorted(p.name for p in written) == sorted(lists.SOURCES)
    for name, url in lists.SOURCES.items():
        assert (tmp_path / "lists" / name).read_bytes() == url.encode()
        assert f"{name}: {url}" in (tmp_path / "lists" / "VERSIONS.txt").read_text(encoding="utf-8")


def test_fetch_tranco_keeps_top_n(tmp_path, monkeypatch):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("top-1m.csv", "".join(f"{i},site{i}.com\n" for i in range(1, 11)))
    monkeypatch.setattr(lists, "_get", lambda url: buf.getvalue())
    out = lists.fetch_tranco(tmp_path / "sites" / "tranco.csv", 3)
    with out.open(newline="", encoding="utf-8") as fh:
        assert list(csv.reader(fh)) == [
            ["rank", "domain"], ["1", "site1.com"], ["2", "site2.com"], ["3", "site3.com"]]


def test_cli_reports_empty_site_list_and_bad_conditions(tmp_path):
    from typer.testing import CliRunner

    from gpcheck.cli import app

    empty = tmp_path / "empty.txt"
    empty.write_text("# nothing here\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["policy", str(empty)])
    assert result.exit_code == 1 and "contains no sites" in result.output

    sites = tmp_path / "sites.txt"
    sites.write_text("example.com\n", encoding="utf-8")
    result = CliRunner().invoke(app, ["crawl", str(sites), "--conditions", "A,Z", "--no-geo"])
    assert result.exit_code == 1 and "unknown condition" in result.output

    result = CliRunner().invoke(app, ["analyze", str(tmp_path / "missing.jsonl")])
    assert result.exit_code == 1 and "not found" in result.output
