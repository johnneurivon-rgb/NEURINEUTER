
import json
from datetime import datetime, timezone

import pytest

from neurineuter.generation.ground_truth_exporter import (
    export_ground_truth,
    ground_truth_to_dict,
)
from neurineuter.ground_truth.engine import (
    GroundTruthObject,
    GroundTruthSnapshot,
)
from neurineuter.world.vector import Vector3


def create_test_snapshot():
    """Create a sample ground-truth snapshot."""

    vehicle = GroundTruthObject(
        object_id="vehicle-001",
        name="Test_Vehicle",
        object_type="vehicle",
        position=Vector3(10.0, 5.0, 0.0),
        rotation=Vector3(0.0, 0.0, 90.0),
        scale=Vector3(1.0, 1.0, 1.0),
        metadata={"color": "blue", "speed": 20},
    )

    return GroundTruthSnapshot(
        world_name="Test_World",
        snapshot_id="snapshot-001",
        timestamp=datetime(2026, 11, 30, tzinfo=timezone.utc),
        objects=[vehicle],
    )


def test_ground_truth_to_dict_structure():
    snapshot = create_test_snapshot()

    data = ground_truth_to_dict(snapshot)

    assert data["format_version"] == 1
    assert data["coordinate_system"] == "z_up"
    assert data["snapshot"]["world_name"] == "Test_World"
    assert data["snapshot"]["snapshot_id"] == "snapshot-001"
    assert data["snapshot"]["object_count"] == 1


def test_ground_truth_to_dict_object_labels():
    snapshot = create_test_snapshot()

    data = ground_truth_to_dict(snapshot)
    vehicle = data["snapshot"]["objects"][0]

    assert vehicle["object_id"] == "vehicle-001"
    assert vehicle["name"] == "Test_Vehicle"
    assert vehicle["type"] == "vehicle"
    assert vehicle["position"] == {"x": 10.0, "y": 5.0, "z": 0.0}
    assert vehicle["rotation"] == {"x": 0.0, "y": 0.0, "z": 90.0}
    assert vehicle["scale"] == {"x": 1.0, "y": 1.0, "z": 1.0}
    assert vehicle["metadata"] == {"color": "blue", "speed": 20}


def test_ground_truth_to_dict_timestamp():
    snapshot = create_test_snapshot()

    data = ground_truth_to_dict(snapshot)

    assert data["snapshot"]["timestamp"] == "2026-11-30T00:00:00+00:00"


def test_ground_truth_to_dict_empty_snapshot():
    snapshot = create_test_snapshot()
    snapshot.objects = []

    data = ground_truth_to_dict(snapshot)

    assert data["snapshot"]["object_count"] == 0
    assert data["snapshot"]["objects"] == []


def test_ground_truth_to_dict_rejects_invalid_input():
    with pytest.raises(TypeError):
        ground_truth_to_dict("not a snapshot")


def test_ground_truth_to_dict_rejects_non_finite_position():
    snapshot = create_test_snapshot()
    snapshot.objects[0].position = Vector3(float("nan"), 0.0, 0.0)

    with pytest.raises(ValueError, match="non-finite"):
        ground_truth_to_dict(snapshot)


def test_export_ground_truth_creates_json_file(tmp_path):
    snapshot = create_test_snapshot()
    output_path = tmp_path / "exports" / "ground_truth.json"

    result = export_ground_truth(snapshot, output_path)

    assert result == output_path
    assert output_path.exists()

    with output_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    assert data["snapshot"]["world_name"] == "Test_World"
    assert data["snapshot"]["object_count"] == 1


def test_export_ground_truth_creates_parent_directories(tmp_path):
    snapshot = create_test_snapshot()
    output_path = tmp_path / "new" / "nested" / "labels.json"

    export_ground_truth(snapshot, output_path)

    assert output_path.exists()


def test_export_ground_truth_rejects_non_json_metadata(tmp_path):
    snapshot = create_test_snapshot()
    snapshot.objects[0].metadata["unsupported"] = object()

    with pytest.raises(ValueError, match="cannot be exported to JSON"):
        export_ground_truth(snapshot, tmp_path / "invalid.json")
