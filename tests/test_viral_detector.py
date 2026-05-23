"""Tests for the viral detector."""
import pytest
from radar.viral_detector import ViralDetector


@pytest.fixture
def detector() -> ViralDetector:
    return ViralDetector(velocity_threshold=2.0, window_seconds=60)


class TestViralDetector:
    def test_no_signal_low_volume(self, detector: ViralDetector) -> None:
        detector.record_mention("BTC", "twitter", 1000.0)
        result = detector.check_velocity("BTC", "twitter")
        assert result is None

    def test_viral_signal_triggered(self, detector: ViralDetector) -> None:
        base = 1000.0
        for i in range(20):
            detector.record_mention("PEPE", "twitter", base + i)
        signal = detector.check_velocity("PEPE", "twitter")
        assert signal is not None
        assert signal.token == "PEPE"
        assert signal.velocity > 0

    def test_explosive_detection(self, detector: ViralDetector) -> None:
        detector.velocity_threshold = 0.1
        base = 1000.0
        for i in range(50):
            detector.record_mention("WIF", "twitter", base + i * 0.1)
        signal = detector.check_velocity("WIF", "twitter")
        assert signal is not None

    def test_recent_signals(self, detector: ViralDetector) -> None:
        signals = detector.get_recent_signals(hours=1)
        assert isinstance(signals, list)
