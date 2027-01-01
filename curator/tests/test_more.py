import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from curator import __main__ as cli
from curator import check_sources, feeds, filtering, llm
from curator.pipeline import is_duplicate, load_json, write_json

NOW = datetime(2026, 12, 12, 23, 0, tzinfo=timezone.utc)
RSS = b"""<rss><channel><item><title>A</title><link>https://x.org/a</link><description>d</description>
<pubDate>Sat, 12 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>"""
ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>T</title>
<link rel="self" href="https://x/self"/><link rel="alternate" href="https://x.org/t"/>
<summary>s</summary><updated>2026-12-12T10:00:00Z</updated></entry></feed>"""


class FeedsTest(unittest.TestCase):
    def test_atom_link_alternate(self):
        it = feeds.parse_feed(ATOM)[0]
        self.assertEqual(it.link, "https://x.org/t")
        self.assertEqual(it.published.year, 2026)

    def test_rejects_dtd(self):
        with self.assertRaises(ValueError):
            feeds.parse_feed(b'<!DOCTYPE x [<!ENTITY a "b">]><rss/>')

    def test_dates(self):
        self.assertIsNone(feeds.parse_date(""))
        self.assertIsNone(feeds.parse_date("nie data"))
        self.assertEqual(feeds.parse_date("2026-12-12T10:00:00").tzinfo, timezone.utc)

    def test_strip_html(self):
        self.assertEqual(feeds.strip_html("<p>a &amp; <b>b</b></p><script>x</script>"), "a & b")

    def test_fetch_uses_urlopen(self):
        resp = mock.MagicMock()
        resp.__enter__.return_value.read.return_value = b"ok"
        with mock.patch("urllib.request.urlopen", return_value=resp):
            self.assertEqual(feeds.fetch("http://x"), b"ok")


class FilteringTest(unittest.TestCase):
    def test_classify_branches(self):
        c = filtering.classify
        self.assertFalse(c("Wypadek drogowy", "").accepted)
        self.assertFalse(c("", "opis").accepted)
        self.assertTrue(c("Cokolwiek", "", trusted=True).accepted)
        self.assertFalse(c("Rząd zapowiada zmiany", "").accepted)
        self.assertFalse(c("Rząd zapowiada zmiany", "", trusted=False).accepted)
        self.assertIsInstance(filtering.positive_hits("scientists found a breakthrough"), set)


class LlmTest(unittest.TestCase):
    def test_parse_response_variants(self):
        ok = json.dumps([{"id": "a", "good": True, "reason": "r", "title_pl": "T", "summary_pl": "S"},
                         {"id": "b", "good": True, "title_pl": "", "summary_pl": ""},
                         {"id": "zz", "good": True}, "śmieć"])
        out = llm.parse_response("```json\n" + ok + "\n```", {"a", "b"})
        self.assertTrue(out["a"].good)
        self.assertFalse(out["b"].good)
        self.assertNotIn("zz", out)

    def test_judge_batches_and_errors(self):
        calls = []

        def call(batch):
            calls.append(len(batch))
            if len(calls) == 2:
                raise RuntimeError("boom")
            return "[]", {"input": 3, "output": 4}

        judge = llm.make_judge(call, batch=2)
        _, st = judge([{"id": str(i)} for i in range(5)])
        self.assertEqual(st["partie"], 3)
        self.assertEqual(len(st["bledy"]), 1)
        self.assertEqual(st["tokeny_wejscie"], 6)

    def test_anthropic_call(self):
        def resp(stop, text="[]"):
            r = mock.MagicMock(stop_reason=stop)
            r.content = [mock.MagicMock(type="text", text=text)]
            r.usage.input_tokens, r.usage.output_tokens = 5, 6
            return r

        batch = [{"id": "1", "source": "s", "lang": "pl", "title": "t", "description": "d"}]
        fake = mock.MagicMock()
        with mock.patch.dict("sys.modules", {"anthropic": fake}):
            client = fake.Anthropic.return_value
            client.messages.create.return_value = resp("end_turn")
            self.assertEqual(llm.anthropic_call()(batch), ("[]", {"input": 5, "output": 6}))
            for stop in ("refusal", "max_tokens"):
                client.messages.create.return_value = resp(stop)
                with self.assertRaises(RuntimeError):
                    llm.anthropic_call()(batch)


class PipelineTest(unittest.TestCase):
    def test_duplicate_short_titles(self):
        a = {"url": "https://a/1", "title": "Tak"}
        self.assertTrue(is_duplicate(a, {"url": "https://b/2", "title": "tak"}))
        self.assertFalse(is_duplicate(a, {"url": "https://b/2", "title": "nie"}))

    def test_json_io(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sub" / "x.json"
            write_json(p, {"a": "ł"})
            self.assertEqual(load_json(p), {"a": "ł"})
            self.assertIsNone(load_json(Path(d) / "brak.json"))
            self.assertIsNone(load_json(None))
            p.write_text("{zepsute")
            self.assertIsNone(load_json(p))


class CheckSourcesTest(unittest.TestCase):
    SRC = [{"name": "ok", "url": "u1"}, {"name": "bad", "url": "u2"}, {"name": "off", "url": "u3", "enabled": False},
           {"name": "empty", "url": "u4"}, {"name": "old", "url": "u5"}]

    def fetcher(self, url):
        if url == "u1":
            return RSS
        if url == "u4":
            return b"<rss><channel/></rss>"
        if url == "u5":
            return RSS.replace(b"2026", b"2020")
        raise OSError("down")

    def test_check_statuses(self):
        rows = {r["name"]: r["status"] for r in check_sources.check(self.SRC, NOW, self.fetcher)}
        self.assertEqual(rows["ok"], "OK")
        self.assertTrue(rows["bad"].startswith("BŁĄD"))
        self.assertEqual(rows["off"], "wyłączone")
        self.assertEqual(rows["empty"], "PUSTE")
        self.assertEqual(rows["old"], "NIEAKTUALNE")

    def test_main_strict(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            p.write_text(json.dumps(self.SRC))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(check_sources.main(["--sources", str(p)], self.fetcher), 0)
                self.assertEqual(check_sources.main(["--sources", str(p), "--strict"], self.fetcher), 1)


class CliTest(unittest.TestCase):
    def test_requires_key(self):
        with mock.patch.dict("os.environ", {}, clear=True), redirect_stderr(io.StringIO()):
            self.assertEqual(cli.main([]), 2)

    def _run(self, call, tmp):
        src = Path(tmp) / "s.json"
        src.write_text(json.dumps([{"name": "D", "url": "http://d", "region": "pl", "lang": "pl", "trusted": True,
                                    "home": "https://x.org/"}]))
        fresh = datetime.now(timezone.utc).strftime("%a, %d %b %Y %H:%M:%S GMT").encode()
        rss = (b"<rss><channel><item><title>Odkrycie</title><link>https://x.org/a</link><description>d</description>"
               b"<pubDate>" + fresh + b"</pubDate></item></channel></rss>")
        with mock.patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}), \
                mock.patch.object(cli.llm, "anthropic_call", return_value=call), \
                mock.patch("urllib.request.urlopen", return_value=mock.MagicMock(**{"__enter__.return_value.read.return_value": rss})), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return cli.main(["--sources", str(src), "--out", str(Path(tmp) / "out"), "--previous", str(Path(tmp) / "prev")])

    def test_success_writes_feed(self):
        def call(batch):
            return json.dumps([{"id": c["id"], "good": True, "title_pl": "T", "summary_pl": "S"} for c in batch]), {"input": 1, "output": 1}

        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self._run(call, d), 0)
            self.assertEqual(json.loads((Path(d) / "out" / "feed.json").read_text())["count"], 1)

    def test_all_llm_failed_does_not_overwrite(self):
        def call(batch):
            raise RuntimeError("api down")

        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self._run(call, d), 1)
            self.assertFalse((Path(d) / "out" / "feed.json").exists())
