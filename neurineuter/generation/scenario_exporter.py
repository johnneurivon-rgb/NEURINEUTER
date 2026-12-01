
"""Export Project Genesis scenarios into JSON for the 3D viewer."""

import json
import math
from pathlib import Path

from neurineuter.scenarios.scenario import Scenario


def scenario_to_dict(scenario: Scenario) -> dict:
    """Convert a Scenario into a JSON-compatible dictionary."""

    scenario.validate_objects()

    objects = []

    for obj in scenario.objects:
        position = {
            "x": obj.position.x,
            "y": obj.position.y,
            "z": obj.position.z,
        }

        # Reject invalid numerical coordinates.
        if not all(math.isfinite(value) for value in position.values()):
            raise ValueError(
                f"Invalid position for scenario object: {obj.name}"
            )

        objects.append({
            "name": obj.name,
            "type": obj.object_type,
            "position": position,
            "metadata": obj.metadata,
        })

    return {
        "format_version": 1,
        "coordinate_system": "z_up",
        "scenario": {
            "name": scenario.name,
            "description": scenario.description,
            "settings": scenario.settings,
            "object_count": len(objects),
            "objects": objects,
        },
    }


def export_scenario(
    scenario: Scenario,
    output_path: str | Path,
) -> Path:
    """Write a scenario to a JSON file and return its path."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    data = scenario_to_dict(scenario)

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
            f"Scenario contains data that cannot be exported to JSON: {error}"
        ) from error

    return destination
