import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from curator import feeds, llm
from curator.filtering import veto
from curator.pipeline import canonical_url, collect_candidates, item_id, run

FIX = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 12, 23, 0, tzinfo=timezone.utc)
DEMO = (FIX / "demo.xml").read_bytes()
SRC = [{"name": "Demo", "url": "http://demo", "region": "pl", "lang": "pl", "home": "https://example.org/"}]


def fetcher(url):
    return DEMO


def fake_call_all_good(batch):
    rows = [{"id": c["id"], "good": True, "reason": "ok", "title_pl": "PL " + c["title"], "summary_pl": "Skrót. Drugie zdanie."}
            for c in batch]
    return json.dumps(rows, ensure_ascii=False), {"input": 100, "output": 50}


class VetoTest(unittest.TestCase):
    def test_veto_blocks_negatives_only(self):
        self.assertIsNotNone(veto("Wypadek na A2, zginęły dwie osoby", ""))
        self.assertIsNotNone(veto("Sukces naukowców, ale ostrzegają przed ryzykiem", ""))
        self.assertIsNone(veto("Rząd zapowiada zmiany w przepisach", "Projekt trafi do konsultacji."))  # neutralne idzie do LLM


class CollectTest(unittest.TestCase):
    def test_prefilter_age_and_dedupe(self):
        cands, st = collect_candidates(SRC, NOW, set(), [], fetcher=fetcher)
        titles = [c["title"] for c in cands]
        self.assertEqual(st["zbyt_stare"], 1)
        self.assertGreaterEqual(st["weto"], 2)       # wypadek, sukces+ostrzeżenia
        self.assertEqual(st["duplikaty"], 1)         # dwa warianty newsa o recyklingu
        self.assertEqual(sum("recykl" in t for t in titles), 1)
        self.assertTrue(any("Rząd zapowiada" in t for t in titles))  # neutralny idzie do LLM, decyduje LLM

    def test_skip_known_ids_and_limit(self):
        cands, _ = collect_candidates(SRC, NOW, set(), [], fetcher=fetcher)
        skip = {cands[0]["id"]}
        again, st = collect_candidates(SRC, NOW, skip, [], fetcher=fetcher)
        self.assertEqual(st["juz_ocenione"], 1)
        self.assertEqual(len(again), len(cands) - 1)
        limited, st = collect_candidates(SRC, NOW, set(), [], max_candidates=2, fetcher=fetcher)
        self.assertEqual(len(limited), 2)
        self.assertEqual(st["ponad_limit"], len(cands) - 2)

    def test_broken_feed_does_not_stop_others(self):
        def f(url):
            if "bad" in url:
                raise OSError("down")
            return DEMO
        srcs = [{"name": "Bad", "url": "http://bad"}, {"name": "Ok", "url": "http://ok"}]
        cands, st = collect_candidates(srcs, NOW, set(), [], fetcher=f)
        self.assertTrue(cands)
        self.assertEqual(len(st["bledy"]), 1)

    def test_canonical_url_strips_tracking(self):
        self.assertEqual(canonical_url("https://www.X.org/a/?utm_source=z#f"), canonical_url("https://x.org/a"))

    def test_dtd_rejected(self):
        with self.assertRaises(ValueError):
            feeds.parse_feed(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><rss/>')


class LlmParseTest(unittest.TestCase):
    def test_parse_accepts_and_rejects(self):
        text = 'Oto wynik:\n[{"id":"a","good":true,"reason":"r","title_pl":"T","summary_pl":"S."},' \
               '{"id":"b","good":false,"reason":"negatywny","title_pl":"","summary_pl":""},' \
               '{"id":"c","good":true,"reason":"r","title_pl":"","summary_pl":"S"},' \
               '{"id":"zzz","good":true,"title_pl":"T","summary_pl":"S"}]'
        out = llm.parse_response(text, {"a", "b", "c", "d"})
        self.assertTrue(out["a"].good)
        self.assertFalse(out["b"].good)
        self.assertFalse(out["c"].good)          # "good" bez tytułu = nie
        self.assertNotIn("zzz", out)             # nieznane id ignorowane
        self.assertNotIn("d", out)               # brak odpowiedzi = brak oceny

    def test_only_literal_true_counts(self):
        out = llm.parse_response('[{"id":"a","good":"true","title_pl":"T","summary_pl":"S"}]', {"a"})
        self.assertFalse(out["a"].good)

    def test_lengths_clipped(self):
        out = llm.parse_response(json.dumps([{"id": "a", "good": True, "title_pl": "x " * 300, "summary_pl": "y " * 300}]), {"a"})
        self.assertLessEqual(len(out["a"].title), llm.MAX_TITLE + 1)
        self.assertLessEqual(len(out["a"].summary), llm.MAX_SUMMARY + 1)

    def test_garbage_raises(self):
        with self.assertRaises(ValueError):
            llm.parse_response("nie wiem", {"a"})


class RunTest(unittest.TestCase):
    def test_end_to_end_feed_format(self):
        feed, state, stats = run(SRC, NOW, llm.make_judge(fake_call_all_good), None, None, fetcher=fetcher)
        self.assertEqual(feed["version"], 1)
        self.assertEqual(feed["count"], len(feed["items"]))
        self.assertEqual(stats["przyjete"], feed["count"])
        it = feed["items"][0]
        self.assertEqual(set(it), {"id", "title", "summary", "url", "source", "region", "lang", "published"})
        self.assertTrue(it["published"].endswith("Z"))
        self.assertTrue(it["title"].startswith("PL "))
        self.assertEqual(state["rejected"], {})
        # kontrakt z apką: ten sam plik testuje parser Kotlin
        sample = json.loads((Path(__file__).parent.parent.parent / "core/src/test/resources/feed_sample.json").read_text(encoding="utf-8"))
        self.assertEqual(set(sample), set(feed))
        self.assertEqual(set(sample["items"][0]), set(it))

    def test_llm_rejection_is_remembered_and_not_paid_twice(self):
        def reject_all(batch):
            return json.dumps([{"id": c["id"], "good": False, "reason": "neutralny"} for c in batch]), {"input": 1, "output": 1}
        feed, state, stats = run(SRC, NOW, llm.make_judge(reject_all), None, None, fetcher=fetcher)
        self.assertEqual(feed["count"], 0)
        self.assertTrue(state["rejected"])
        calls = []
        def spy(batch):
            calls.append(batch)
            return fake_call_all_good(batch)
        run(SRC, NOW, llm.make_judge(spy), feed, state, fetcher=fetcher)
        self.assertEqual(calls, [])  # nic nowego do oceny

    def test_llm_failure_publishes_nothing_and_retries_later(self):
        def boom(batch):
            raise OSError("api down")
        feed, state, stats = run(SRC, NOW, llm.make_judge(boom), None, None, fetcher=fetcher)
        self.assertEqual(feed["count"], 0)
        self.assertEqual(state["rejected"], {})       # nie zapamiętujemy jako odrzucone
        self.assertTrue(stats["llm"]["bledy"])

    def test_previous_items_kept_until_expired(self):
        feed, _, _ = run(SRC, NOW, llm.make_judge(fake_call_all_good), None, None, fetcher=fetcher)
        later = datetime(2027, 1, 20, tzinfo=timezone.utc)
        feed2, _, _ = run(SRC, later, llm.make_judge(fake_call_all_good), feed, None, fetcher=lambda u: b"<rss><channel/></rss>")
        self.assertEqual(feed2["count"], 0)   # starsze niż 14 dni znikają
        feed3, _, _ = run(SRC, NOW, llm.make_judge(fake_call_all_good), feed, None, fetcher=lambda u: b"<rss><channel/></rss>")
        self.assertEqual(feed3["count"], feed["count"])

    def test_item_id_stable(self):
        self.assertEqual(item_id("https://a.b/c?utm_source=x"), item_id("https://www.a.b/c/"))


if __name__ == "__main__":
    unittest.main()
