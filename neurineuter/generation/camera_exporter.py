"""Export Project Genesis camera configurations into JSON."""

import json
import math
from pathlib import Path

from neurineuter.sensors.camera import CameraSensor


def camera_to_dict(camera: CameraSensor) -> dict:
    """Convert a CameraSensor into a JSON-compatible dictionary."""

    position = camera.config.position
    rotation = camera.rotation

    numeric_values = {
        "position_x": position.x,
        "position_y": position.y,
        "position_z": position.z,
        "rotation_x": rotation.x,
        "rotation_y": rotation.y,
        "rotation_z": rotation.z,
        "field_of_view": camera.field_of_view,
        "near_clip": camera.near_clip,
        "far_clip": camera.far_clip,
    }

    for name, value in numeric_values.items():
        if not math.isfinite(value):
            raise ValueError(
                f"Camera contains a non-finite value: {name}"
            )

    return {
        "format_version": 1,
        "coordinate_system": "z_up",
        "camera": {
            "sensor_id": camera.sensor_id,
            "name": camera.config.name,
            "sensor_type": camera.config.sensor_type,
            "enabled": camera.config.enabled,
            "resolution": {
                "width": camera.width,
                "height": camera.height,
            },
            "field_of_view": camera.field_of_view,
            "position": {
                "x": position.x,
                "y": position.y,
                "z": position.z,
            },
            "rotation": {
                "x": rotation.x,
                "y": rotation.y,
                "z": rotation.z,
            },
            "near_clip": camera.near_clip,
            "far_clip": camera.far_clip,
            "metadata": camera.config.metadata,
        },
    }


def export_camera_config(
    camera: CameraSensor,
    output_path: str | Path,
) -> Path:
    """Write camera configuration to JSON and return its path."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    data = camera_to_dict(camera)

    try:
        with destination.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                allow_nan=False,
            )
            file.write("\n")

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"Camera configuration cannot be exported to JSON: {error}"
        ) from error

    return destination
