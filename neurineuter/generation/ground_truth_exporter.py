
"""Export Project Genesis ground-truth snapshots into JSON."""

import json
import math
from datetime import datetime
from pathlib import Path

from neurineuter.ground_truth.engine import GroundTruthSnapshot


def _vector_to_dict(vector) -> dict:
    """Convert a Vector3 into a JSON-compatible dictionary."""

    values = {
        "x": vector.x,
        "y": vector.y,
        "z": vector.z,
    }

    for name, value in values.items():
        if not math.isfinite(value):
            raise ValueError(
                f"Ground-truth vector contains a non-finite value: {name}"
            )

    return values


def ground_truth_to_dict(snapshot: GroundTruthSnapshot) -> dict:
    """Convert a ground-truth snapshot into a JSON-compatible dictionary."""

    if not isinstance(snapshot, GroundTruthSnapshot):
        raise TypeError("Expected a GroundTruthSnapshot instance.")

    if not isinstance(snapshot.timestamp, datetime):
        raise ValueError("Snapshot timestamp must be a datetime.")

    objects = []

    for obj in snapshot.objects:
        objects.append({
            "object_id": obj.object_id,
            "name": obj.name,
            "type": obj.object_type,
            "position": _vector_to_dict(obj.position),
            "rotation": _vector_to_dict(obj.rotation),
            "scale": _vector_to_dict(obj.scale),
            "metadata": obj.metadata,
        })

    return {
        "format_version": 1,
        "coordinate_system": "z_up",
        "snapshot": {
            "snapshot_id": snapshot.snapshot_id,
            "world_name": snapshot.world_name,
            "timestamp": snapshot.timestamp.isoformat(),
            "object_count": len(objects),
            "objects": objects,
        },
    }


def export_ground_truth(
    snapshot: GroundTruthSnapshot,
    output_path: str | Path,
) -> Path:
    """Write a ground-truth snapshot to JSON and return its path."""

    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    data = ground_truth_to_dict(snapshot)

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
            f"Ground-truth snapshot cannot be exported to JSON: {error}"
        ) from error

    return destination
