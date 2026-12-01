
import json
from datetime import datetime, timezone

import pytest

from neurineuter.generation.dataset_exporter import (
    observation_to_dict,
    dataset_to_dict,
    export_dataset,
)
from neurineuter.scenarios.scenario import Scenario, ScenarioObject
from neurineuter.sensors.base import SensorObservation, SensorConfig
from neurineuter.sensors.camera import CameraSensor
from neurineuter.ground_truth.engine import (
    GroundTruthObject,
    GroundTruthSnapshot,
)
from neurineuter.world.vector import Vector3


def create_dataset_inputs():
    scenario = Scenario(name="Test_World")
    scenario.add_object(
        ScenarioObject(
            name="Test_Vehicle",
            object_type="vehicle",
            position=Vector3(10, 5, 0),
        )
    )

    observation = SensorObservation(
        sensor_id="sensor-001",
        sensor_type="position",
        timestamp="2026-12-01T10:00:00+00:00",
        data={
            "world_name": "Test_World",
            "object_count": 1,
            "objects": [
                {
                    "object_id": "vehicle-001",
                    "name": "Test_Vehicle",
                    "object_type": "vehicle",
                    "position": {"x": 10, "y": 5, "z": 0},
                }
            ],
        },
    )

    camera = CameraSensor(
        SensorConfig(
            name="Front_Camera",
            sensor_type="camera",
        )
    )

    ground_truth = GroundTruthSnapshot(
        world_name="Test_World",
        snapshot_id="snapshot-001",
        timestamp=datetime(2026, 12, 1, tzinfo=timezone.utc),
        objects=[
            GroundTruthObject(
                object_id="vehicle-001",
                name="Test_Vehicle",
                object_type="vehicle",
                position=Vector3(10, 5, 0),
                rotation=Vector3(),
                scale=Vector3(1, 1, 1),
                metadata={},
            )
        ],
    )

    return scenario, [observation], [camera], ground_truth


def test_observation_to_dict():
    _, observations, _, _ = create_dataset_inputs()

    data = observation_to_dict(observations[0])

    assert data["observation"]["sensor_type"] == "position"
    assert data["observation"]["sensor_id"] == "sensor-001"


def test_observation_to_dict_rejects_invalid_input():
    with pytest.raises(TypeError):
        observation_to_dict("invalid")


def test_dataset_to_dict_structure():
    inputs = create_dataset_inputs()

    data = dataset_to_dict(*inputs)

    assert data["format_version"] == 1
    assert data["coordinate_system"] == "z_up"
    assert data["scenario_name"] == "Test_World"
    assert data["counts"]["objects"] == 1
    assert data["counts"]["observations"] == 1
    assert data["counts"]["cameras"] == 1
    assert data["counts"]["ground_truth_objects"] == 1


def test_dataset_to_dict_contains_all_components():
    data = dataset_to_dict(*create_dataset_inputs())

    assert "scenario" in data
    assert "observations" in data
    assert "cameras" in data
    assert "ground_truth" in data


def test_dataset_to_dict_rejects_invalid_scenario():
    _, observations, cameras, ground_truth = create_dataset_inputs()

    with pytest.raises(TypeError):
        dataset_to_dict(
            "invalid",
            observations,
            cameras,
            ground_truth,
        )


def test_dataset_to_dict_rejects_mismatched_world():
    scenario, observations, cameras, ground_truth = (
        create_dataset_inputs()
    )

    ground_truth.world_name = "Different_World"

    with pytest.raises(ValueError, match="must match"):
        dataset_to_dict(
            scenario,
            observations,
            cameras,
            ground_truth,
        )


def test_export_dataset_creates_files(tmp_path):
    inputs = create_dataset_inputs()

    output = tmp_path / "dataset"

    result = export_dataset(*inputs, output)

    assert result == output
    assert (output / "manifest.json").exists()
    assert (output / "scenario.json").exists()
    assert (
        output / "observations" / "position_observations.json"
    ).exists()
    assert (
        output / "sensors" / "camera_config.json"
    ).exists()
    assert (
        output / "ground_truth" / "ground_truth.json"
    ).exists()


def test_export_dataset_manifest(tmp_path):
    inputs = create_dataset_inputs()

    output = export_dataset(
        *inputs,
        tmp_path / "dataset",
    )

    with (output / "manifest.json").open(
        encoding="utf-8"
    ) as file:
        manifest = json.load(file)

    assert manifest["scenario_name"] == "Test_World"
    assert manifest["counts"]["objects"] == 1
    assert len(manifest["files"]) == 4


def test_export_dataset_rejects_non_json_metadata(tmp_path):
    scenario, observations, cameras, ground_truth = (
        create_dataset_inputs()
    )

    scenario.settings["invalid"] = object()

    with pytest.raises(ValueError, match="Dataset cannot be exported"):
        export_dataset(
            scenario,
            observations,
            cameras,
            ground_truth,
            tmp_path / "invalid",
        )
