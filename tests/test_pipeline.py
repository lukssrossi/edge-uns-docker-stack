import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_nodered_flows_valid_json():
    flows = json.loads((ROOT / "nodered" / "flows.json").read_text(encoding="utf-8"))
    assert isinstance(flows, list)
    types = {node.get("type") for node in flows}
    assert {"tab", "mqtt-broker", "mqtt out", "http request"}.issubset(types)


def test_plc_simulator_syntax():
    source = (ROOT / "simulator" / "plc_simulator.py").read_text(encoding="utf-8")
    compile(source, "plc_simulator.py", "exec")
