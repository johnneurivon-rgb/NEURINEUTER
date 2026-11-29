from dataclasses import dataclass, field
from uuid import uuid4

from neurineuter.world.transform import Transform


@dataclass
class WorldObject:
    """An individual entity inside a simulated world."""

    name: str
    object_id: str = field(
        default_factory=lambda: str(uuid4())
    )
    transform: Transform = field(default_factory=Transform)
    object_type: str = "generic"
    metadata: dict[str, object] = field(default_factory=dict)

    def set_position(self, x: float, y: float, z: float) -> None:
        from neurineuter.world.vector import Vector3

        self.transform.position = Vector3(x, y, z)