
from dataclasses import dataclass, field
import math

from neurineuter.world.object import WorldObject
from neurineuter.world.vector import Vector3


@dataclass(frozen=True)
class BoxCollider:
    """Defines an axis-aligned box around a world object."""

    half_extents: Vector3 = field(
        default_factory=lambda: Vector3(0.5, 0.5, 0.5)
    )

    def __post_init__(self) -> None:
        components = (
            self.half_extents.x,
            self.half_extents.y,
            self.half_extents.z,
        )

        if not all(math.isfinite(value) and value > 0 for value in components):
            raise ValueError(
                "Collider half-extents must be finite positive numbers."
            )

    def overlaps(
        self,
        first: WorldObject,
        other: WorldObject,
        other_collider: "BoxCollider",
    ) -> bool:
        """Checks whether two axis-aligned boxes overlap."""

        first_position = first.transform.position
        other_position = other.transform.position

        return (
            abs(first_position.x - other_position.x)
            <= self.half_extents.x + other_collider.half_extents.x
            and
            abs(first_position.y - other_position.y)
            <= self.half_extents.y + other_collider.half_extents.y
            and
            abs(first_position.z - other_position.z)
            <= self.half_extents.z + other_collider.half_extents.z
        )
