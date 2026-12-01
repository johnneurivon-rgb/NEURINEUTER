
"""Build, visualize, and capture synthetic data from a scenario."""

import json
from pathlib import Path

from neurineuter.scenarios.scenario import Scenario, ScenarioObject
from neurineuter.scenarios.manager import ScenarioManager
from neurineuter.world.vector import Vector3

from neurineuter.generation.scenario_exporter import export_scenario
from neurineuter.generation.camera_exporter import export_camera_config
from neurineuter.generation.ground_truth_exporter import export_ground_truth
from neurineuter.generation.dataset_exporter import export_dataset

from neurineuter.ground_truth.engine import GroundTruthEngine

from neurineuter.sensors.base import SensorConfig
from neurineuter.sensors.position import PositionSensor
from neurineuter.sensors.camera import CameraSensor


# --------------------------------------------------
# 1. CREATE THE SCENARIO
# --------------------------------------------------

scenario = Scenario(
    name="African_Urban_Road",
    description="A sample African urban environment."
)


# --------------------------------------------------
# 2. ADD SCENARIO OBJECTS
# --------------------------------------------------

scenario.add_object(
    ScenarioObject(
        name="Main_Road",
        object_type="road",
        position=Vector3(0, 0, 0)
    )
)

scenario.add_object(
    ScenarioObject(
        name="Building_01",
        object_type="building",
        position=Vector3(10, 5, 0)
    )
)

scenario.add_object(
    ScenarioObject(
        name="Vehicle_01",
        object_type="vehicle",
        position=Vector3(2, 0, 0)
    )
)

scenario.add_object(
    ScenarioObject(
        name="Street_Lamp_01",
        object_type="street_lamp",
        position=Vector3(5, 3, 0)
    )
)


# --------------------------------------------------
# 3. BUILD THE SIMULATED WORLD
# --------------------------------------------------

manager = ScenarioManager()
manager.register_scenario(scenario)
world = manager.build_world(scenario.name)


# --------------------------------------------------
# 4. DISPLAY THE WORLD
# --------------------------------------------------

print("\n====================================")
print("       NEURINEUTER WORLD PREVIEW")
print("====================================")

print(f"Scenario: {world.name}")
print(f"Description: {scenario.description}")
print(f"Total objects: {world.object_count()}")

print("\nOBJECTS IN SIMULATED WORLD")
print("------------------------------------")

for obj in world.objects.values():
    position = obj.transform.position

    print(f"\nName: {obj.name}")
    print(f"Type: {obj.object_type}")
    print(
        f"Position: X={position.x}, "
        f"Y={position.y}, Z={position.z}"
    )


# --------------------------------------------------
# 5. PREPARE THE VIEWER EXPORT DIRECTORY
# --------------------------------------------------

project_root = Path(__file__).resolve().parent.parent

public_directory = project_root / "visualizer" / "public"
public_directory.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 6. EXPORT SCENARIO DATA FOR THE VIEWER
# --------------------------------------------------

scenario_path = public_directory / "scenario.json"

exported_file = export_scenario(
    scenario,
    scenario_path
)

print("\n====================================")
print("       SCENARIO EXPORT COMPLETE")
print("====================================")

print(f"Exported to: {exported_file}")


# --------------------------------------------------
# 7. INITIALIZE THE POSITION SENSOR
# --------------------------------------------------

sensor_config = SensorConfig(
    name="Urban_Position_Sensor",
    sensor_type="position",
    update_rate=1.0,
    enabled=True,
)

position_sensor = PositionSensor(
    config=sensor_config,
    world=world,
)


# --------------------------------------------------
# 8. CAPTURE POSITION OBSERVATIONS
# --------------------------------------------------

observation = position_sensor.capture()

print("\n====================================")
print("       POSITION SENSOR REPORT")
print("====================================")

print(f"Sensor ID: {observation.sensor_id}")
print(f"Sensor Type: {observation.sensor_type}")
print(f"Timestamp: {observation.timestamp}")

print("\nCAPTURED OBJECTS")
print("------------------------------------")

for obj in observation.data["objects"]:
    position = obj["position"]

    print(f"\nName: {obj['name']}")
    print(f"Type: {obj['object_type']}")
    print(
        f"Coordinates: X={position['x']}, "
        f"Y={position['y']}, Z={position['z']}"
    )


# --------------------------------------------------
# 9. EXPORT POSITION SENSOR DATA FOR THE VIEWER
# --------------------------------------------------

sensor_output = {
    "format_version": 1,
    "scenario_name": scenario.name,
    "sensor": {
        "sensor_id": observation.sensor_id,
        "sensor_name": sensor_config.name,
        "sensor_type": observation.sensor_type,
        "timestamp": observation.timestamp,
    },
    "observation": observation.data,
}

sensor_path = public_directory / "position_observations.json"

with sensor_path.open("w", encoding="utf-8") as file:
    json.dump(
        sensor_output,
        file,
        indent=4,
        ensure_ascii=False,
        allow_nan=False,
    )
    file.write("\n")

print("\n====================================")
print("       POSITION DATA EXPORTED")
print("====================================")

print(f"Exported to: {sensor_path}")


# --------------------------------------------------
# 10. INITIALIZE THE CAMERA SENSOR
# --------------------------------------------------

camera_config = SensorConfig(
    name="Urban_Main_Camera",
    sensor_type="camera",
    position=Vector3(2, -8, 4),
    update_rate=30.0,
    enabled=True,
    metadata={
        "purpose": "Urban environment observation",
        "mount": "fixed_virtual_camera",
    },
)

camera_sensor = CameraSensor(
    config=camera_config,
    width=1280,
    height=720,
    field_of_view=60.0,
    near_clip=0.1,
    far_clip=1000.0,
    rotation=Vector3(0, 0, 0),
)


# --------------------------------------------------
# 11. EXPORT CAMERA CONFIGURATION FOR THE VIEWER
# --------------------------------------------------

camera_path = public_directory / "camera_config.json"

exported_camera = export_camera_config(
    camera_sensor,
    camera_path,
)

print("\n====================================")
print("       CAMERA CONFIG EXPORTED")
print("====================================")

print(f"Camera: {camera_config.name}")
print(f"Resolution: {camera_sensor.width} x {camera_sensor.height}")
print(f"Field of view: {camera_sensor.field_of_view}")
print(f"Exported to: {exported_camera}")


# --------------------------------------------------
# 12. CAPTURE AND EXPORT GROUND TRUTH
# --------------------------------------------------

ground_truth_engine = GroundTruthEngine()

ground_truth_snapshot = ground_truth_engine.capture(world)

ground_truth_path = public_directory / "ground_truth.json"

exported_ground_truth = export_ground_truth(
    ground_truth_snapshot,
    ground_truth_path,
)

print("\n====================================")
print("       GROUND TRUTH EXPORTED")
print("====================================")

print(f"Snapshot ID: {ground_truth_snapshot.snapshot_id}")
print(f"World: {ground_truth_snapshot.world_name}")
print(f"Objects labeled: {len(ground_truth_snapshot.objects)}")
print(f"Timestamp: {ground_truth_snapshot.timestamp}")
print(f"Exported to: {exported_ground_truth}")


# --------------------------------------------------
# 13. GENERATE THE COMPLETE DATASET
# --------------------------------------------------

dataset_directory = (
    project_root
    / "generated_datasets"
    / scenario.name
)

exported_dataset = export_dataset(
    scenario=scenario,
    observations=[observation],
    cameras=[camera_sensor],
    ground_truth=ground_truth_snapshot,
    output_directory=dataset_directory,
)

manifest_path = exported_dataset / "manifest.json"

print("\n====================================")
print("       DATASET GENERATION COMPLETE")
print("====================================")

print(f"Dataset directory: {exported_dataset}")
print(f"Manifest: {manifest_path}")

print("\nDATASET CONTENTS")
print("------------------------------------")
print("1. manifest.json")
print("2. scenario.json")
print("3. observations/position_observations.json")
print("4. sensors/camera_config.json")
print("5. ground_truth/ground_truth.json")


# --------------------------------------------------
# 14. PROJECT SUMMARY
# --------------------------------------------------

print("\n====================================")
print("       PROJECT GENESIS COMPLETE")
print("====================================")

print("VIEWER FILES:")
print(f"1. {scenario_path}")
print(f"2. {sensor_path}")
print(f"3. {camera_path}")
print(f"4. {ground_truth_path}")

print("\nCOMPLETE DATASET:")
print(f"{exported_dataset}")

print("\nAll dataset components exported successfully.")
