import os
import tempfile
import threading
import unittest
from unittest import mock

from src.llm import cache, explabs


class ReservationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.patch = mock.patch.multiple(
            cache,
            CACHE_DIR=self.tmp.name,
            LEDGER=os.path.join(self.tmp.name, "ledger.jsonl"),
            RESERVED=os.path.join(self.tmp.name, "reservations.jsonl"),
            LOCK=os.path.join(self.tmp.name, "reservations.lock"),
        )
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.tmp.cleanup()

    def test_reserve_and_release(self):
        rid = cache.reserve(0.25)
        self.assertAlmostEqual(cache.outstanding_usd(), 0.25)
        cache.release(rid)
        self.assertEqual(cache.outstanding_usd(), 0.0)

    def test_reserve_within_rejects_over_cap(self):
        cache.reserve(0.6)
        with self.assertRaises(RuntimeError):
            cache.reserve_within(0.5, 1.0)

    def test_release_frees_capacity(self):
        rid = cache.reserve_within(0.6, 1.0)
        with self.assertRaises(RuntimeError):
            cache.reserve_within(0.6, 1.0)
        cache.release(rid)
        rid2 = cache.reserve_within(0.6, 1.0)
        cache.release(rid2)

    def test_spent_ledger_counts_against_limit(self):
        cache.ledger_append({"kind": "chat", "model": "m",
                             "cost_usd": 0.8, "ts": 0})
        with self.assertRaises(RuntimeError):
            cache.reserve_within(0.3, 1.0)
        rid = cache.reserve_within(0.1, 1.0)
        cache.release(rid)

    def test_stale_reservation_expires(self):
        with cache._locked():
            cache._rewrite([{"rid": "old", "cost_usd": 5.0,
                             "ts": 0, "ttl_s": 1}])
        self.assertEqual(cache.outstanding_usd(), 0.0)
        rid = cache.reserve_within(0.5, 1.0)
        cache.release(rid)

    def test_concurrent_reservations_never_exceed_cap(self):
        ok, bad = [], []

        def worker():
            try:
                ok.append(cache.reserve_within(0.3, 1.0))
            except RuntimeError:
                bad.append(1)

        ts = [threading.Thread(target=worker) for _ in range(8)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        self.assertEqual(len(ok), 3)
        self.assertLessEqual(cache.outstanding_usd(), 1.0)

    def test_chat_releases_reservation_on_failure(self):
        with mock.patch.object(explabs, "_post", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                explabs.chat("deepseek-v4.1-flash",
                             [{"role": "user", "content": "hi"}])
        self.assertEqual(cache.outstanding_usd(), 0.0)

    def test_embed_releases_reservation_on_failure(self):
        with mock.patch.object(explabs, "_post", side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                explabs.embed(["hello world"])
        self.assertEqual(cache.outstanding_usd(), 0.0)


class EstimateTest(unittest.TestCase):
    def test_estimates_positive(self):
        e = explabs._estimate_chat("deepseek-v4.1-flash",
                                   [{"role": "user", "content": "x" * 400}], 256)
        self.assertGreater(e, 0.0)
        self.assertGreater(explabs._estimate_embed("text-embedding-3-small",
                                                   ["x" * 400]), 0.0)

    def test_unknown_model_uses_expensive_price(self):
        self.assertEqual(explabs._safe_price("mystery"),
                         (max(p[0] for p in explabs.PRICES.values()),
                          max(p[1] for p in explabs.PRICES.values())))


if __name__ == "__main__":
    unittest.main()
