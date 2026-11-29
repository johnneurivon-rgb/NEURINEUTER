
from dataclasses import dataclass, field
import math

from neurineuter.world.vector import Vector3


@dataclass
class PhysicsBody:
    """Stores the physical properties of a simulated object."""

    mass: float = 1.0
    velocity: Vector3 = field(default_factory=Vector3)
    acceleration: Vector3 = field(default_factory=Vector3)
    accumulated_force: Vector3 = field(default_factory=Vector3)
    use_gravity: bool = True
    is_static: bool = False

    def __post_init__(self) -> None:
        if not math.isfinite(self.mass) or self.mass <= 0:
            raise ValueError("Mass must be a finite positive number.")

    def apply_force(self, force: Vector3) -> None:
        """Adds a finite force to the body."""

        components = (force.x, force.y, force.z)

        if not all(math.isfinite(value) for value in components):
            raise ValueError("Force components must be finite numbers.")

        if not self.is_static:
            self.accumulated_force = self.accumulated_force + force

    def clear_forces(self) -> None:
        """Resets accumulated forces after a physics update."""

        self.accumulated_force = Vector3()
