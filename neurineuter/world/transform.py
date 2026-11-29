from dataclasses import dataclass, field

from neurineuter.world.vector import Vector3


@dataclass
class Transform:
    """Defines an object's position, rotation, and scale."""

    position: Vector3 = field(default_factory=Vector3)
    rotation: Vector3 = field(default_factory=Vector3)
    scale: Vector3 = field(
        default_factory=lambda: Vector3(1.0, 1.0, 1.0)
    )