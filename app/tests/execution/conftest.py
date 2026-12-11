import pytest

from tests.execution.fake_support import FakeProbe


@pytest.fixture
def fake_probe(monkeypatch: pytest.MonkeyPatch) -> FakeProbe:
    probe = FakeProbe()
    probe.install(monkeypatch)
    return probe
