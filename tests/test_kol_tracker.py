"""Tests for the KOL tracker."""
import pytest
from radar.kol_tracker import KOLTracker


@pytest.fixture
def tracker() -> KOLTracker:
    return KOLTracker(min_followers=1000)


class TestKOLTracker:
    def test_register_kol(self, tracker: KOLTracker) -> None:
        profile = tracker.register_kol("cryptoking", "twitter", 50000)
        assert profile.handle == "cryptoking"
        assert profile.followers == 50000

    def test_record_and_resolve_call(self, tracker: KOLTracker) -> None:
        tracker.register_kol("trader1", "twitter", 20000)
        tracker.record_call("trader1", "twitter", "BTC", "long", 1000.0)
        tracker.resolve_call("trader1", "twitter", "BTC", True)
        top = tracker.get_top_kols(5)
        assert len(top) >= 1
        assert top[0].successful_calls == 1

    def test_credibility_tiers(self, tracker: KOLTracker) -> None:
        profile = tracker.register_kol("whale", "twitter", 500000, credibility=0.9)
        assert profile.tier == "S"

    def test_top_kols_sorted(self, tracker: KOLTracker) -> None:
        tracker.register_kol("a", "twitter", 10000, credibility=0.3)
        tracker.register_kol("b", "twitter", 20000, credibility=0.9)
        top = tracker.get_top_kols(2)
        assert top[0].handle == "b"
