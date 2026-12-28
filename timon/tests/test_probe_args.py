"""Probe configuration errors must stop execution before probes run."""
from types import SimpleNamespace

import pytest

from timon.probes.probes import Probe
from timon.probes.probes import SubProcBprobe
from timon.state import TMonQueue


def probe_args(**overrides):
    args = dict(
        name="srv1_probe1", t_next=0, interval=120, failinterval=60,
    )
    args.update(overrides)
    return args


def test_unknown_arguments_are_rejected():
    with pytest.raises(TypeError) as error:
        Probe(**probe_args(timout=10, obsolete="private value"))

    message = str(error.value)
    assert "srv1_probe1" in message
    assert "obsolete, timout" in message
    assert "private value" not in message


@pytest.mark.parametrize("metadata", [
    {"schedule": "1m"},
    {"done_cb": None},
    {"probe": "probe1"},
    {"cls": "timon.probes.probes.Probe"},
    {"host": "srv1"},
    {"extra": {"custom_label": "anything"}},
])
def test_framework_metadata_is_accepted(metadata):
    assert Probe(**probe_args(**metadata)).name == "srv1_probe1"


def test_subclass_arguments_are_accepted():
    probe = SubProcBprobe(**probe_args(cmd=["echo", "OK"], timeout=10))
    assert probe.cmd == ["echo", "OK"]
    assert probe.timeout == 10


def test_subclass_rejects_unknown_arguments():
    with pytest.raises(TypeError, match="timout"):
        SubProcBprobe(**probe_args(cmd=["echo", "OK"], timout=10))


def test_queue_propagates_configuration_error():
    name = "srv1_probe1"
    state = SimpleNamespace(
        probes={name: {
            "name": name,
            "cls": "timon.probes.probes.Probe",
            "probe": "probe1",
            "host": "srv1",
            "schedule": "1m",
            "extra": {},
            "timout": 10,
        }},
        state={"task_queue": {
            "heap": [[0, name]],
            "sched_dict": {name: probe_args()},
        }},
    )
    queue = TMonQueue(state)
    with pytest.raises(TypeError, match="timout"):
        list(queue.get_probes(now=1))
