
"""Build and export complete Project Genesis datasets."""

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from neurineuter.scenarios.scenario import Scenario
from neurineuter.sensors.base import SensorObservation
from neurineuter.sensors.camera import CameraSensor
from neurineuter.ground_truth.engine import GroundTruthSnapshot

from neurineuter.generation.scenario_exporter import scenario_to_dict
from neurineuter.generation.camera_exporter import camera_to_dict
from neurineuter.generation.ground_truth_exporter import ground_truth_to_dict


def observation_to_dict(observation: SensorObservation) -> dict:
    """Convert a sensor observation into JSON-compatible data."""

    if not isinstance(observation, SensorObservation):
        raise TypeError("Expected a SensorObservation instance.")

    if not observation.timestamp:
        raise ValueError("Observation timestamp cannot be empty.")

    return {
        "format_version": 1,
        "observation": {
            "observation_id": observation.observation_id,
            "sensor_id": observation.sensor_id,
            "sensor_type": observation.sensor_type,
            "timestamp": observation.timestamp,
            "data": observation.data,
            "metadata": observation.metadata,
        },
    }


def dataset_to_dict(
    scenario: Scenario,
    observations: list[SensorObservation],
    cameras: list[CameraSensor],
    ground_truth: GroundTruthSnapshot,
) -> dict:
    """Combine scenario, sensor and ground-truth data."""

    if not isinstance(scenario, Scenario):
        raise TypeError("Expected a Scenario instance.")

    if not isinstance(ground_truth, GroundTruthSnapshot):
        raise TypeError("Expected a GroundTruthSnapshot instance.")

    if not isinstance(observations, list):
        raise TypeError("Observations must be provided as a list.")

    if not isinstance(cameras, list):
        raise TypeError("Cameras must be provided as a list.")

    observation_data = [
        observation_to_dict(item) for item in observations
    ]

    camera_data = [
        camera_to_dict(camera) for camera in cameras
    ]

    scenario_data = scenario_to_dict(scenario)
    ground_truth_data = ground_truth_to_dict(ground_truth)

    if scenario.name != ground_truth.world_name:
        raise ValueError(
            "Scenario name must match the ground-truth world name."
        )

    return {
        "format_version": 1,
        "dataset_id": str(uuid4()),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "coordinate_system": "z_up",
        "scenario_name": scenario.name,
        "counts": {
            "objects": scenario.object_count(),
            "observations": len(observation_data),
            "cameras": len(camera_data),
            "ground_truth_objects": (
                ground_truth_data["snapshot"]["object_count"]
            ),
        },
        "scenario": scenario_data,
        "observations": observation_data,
        "cameras": camera_data,
        "ground_truth": ground_truth_data,
    }


def export_dataset(
    scenario: Scenario,
    observations: list[SensorObservation],
    cameras: list[CameraSensor],
    ground_truth: GroundTruthSnapshot,
    output_directory: str | Path,
) -> Path:
    """Export a complete dataset directory."""

    destination = Path(output_directory)

    dataset = dataset_to_dict(
        scenario,
        observations,
        cameras,
        ground_truth,
    )

    directories = {
        "observations": destination / "observations",
        "sensors": destination / "sensors",
        "ground_truth": destination / "ground_truth",
    }

    for directory in directories.values():
        directory.mkdir(parents=True, exist_ok=True)

    files = {
        "scenario": destination / "scenario.json",
        "observations": (
            directories["observations"] / "position_observations.json"
        ),
        "camera": directories["sensors"] / "camera_config.json",
        "ground_truth": (
            directories["ground_truth"] / "ground_truth.json"
        ),
    }

    contents = {
        files["scenario"]: dataset["scenario"],
        files["observations"]: {
            "format_version": 1,
            "observations": dataset["observations"],
        },
        files["camera"]: {
            "cameras": dataset["cameras"],
        },
        files["ground_truth"]: dataset["ground_truth"],
    }

    manifest = {
        "format_version": dataset["format_version"],
        "dataset_id": dataset["dataset_id"],
        "created_at": dataset["created_at"],
        "coordinate_system": dataset["coordinate_system"],
        "scenario_name": dataset["scenario_name"],
        "counts": dataset["counts"],
        "files": [
            "scenario.json",
            "observations/position_observations.json",
            "sensors/camera_config.json",
            "ground_truth/ground_truth.json",
        ],
    }

    contents[destination / "manifest.json"] = manifest

    try:
        for path, content in contents.items():
            with path.open("w", encoding="utf-8") as file:
                json.dump(
                    content,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    allow_nan=False,
                )
                file.write("\n")

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Dataset cannot be exported to JSON: {error}"
        ) from error

    return destination
