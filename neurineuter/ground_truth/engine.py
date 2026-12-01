
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


@dataclass
class GroundTruthObject:
    """Ground-truth labels describing one simulated object."""

    object_id: str
    name: str
    object_type: str
    position: Vector3
    rotation: Vector3
    scale: Vector3
    metadata: dict[str, object] = field(default_factory=dict)


@dataclass
class GroundTruthSnapshot:
    """A labeled snapshot of a simulated world at a point in time."""

    world_name: str
    snapshot_id: str = field(
        default_factory=lambda: str(uuid4())
    )
    timestamp: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    objects: list[GroundTruthObject] = field(default_factory=list)


class GroundTruthEngine:
    """Captures ground-truth labels from simulated worlds."""

    def capture(self, world: World) -> GroundTruthSnapshot:
        if not isinstance(world, World):
            raise TypeError("Expected a World instance.")

        snapshot = GroundTruthSnapshot(
            world_name=world.name
        )

        for world_object in world.objects.values():
            label = GroundTruthObject(
                object_id=world_object.object_id,
                name=world_object.name,
                object_type=world_object.object_type,
                position=deepcopy(world_object.transform.position),
                rotation=deepcopy(world_object.transform.rotation),
                scale=deepcopy(world_object.transform.scale),
                metadata=deepcopy(world_object.metadata),
            )

            snapshot.objects.append(label)

        return snapshot
