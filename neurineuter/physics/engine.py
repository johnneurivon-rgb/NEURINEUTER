
import math

from neurineuter.physics.body import PhysicsBody
from neurineuter.world.object import WorldObject
from neurineuter.world.vector import Vector3
from neurineuter.world.world import World


class PhysicsEngine:
    """Updates physical bodies inside a simulated world."""

    def __init__(
        self,
        gravity: Vector3 | None = None,
    ) -> None:
        self.gravity = (
            gravity
            if gravity is not None
            else Vector3(0.0, 0.0, -9.81)
        )

        components = (
            self.gravity.x,
            self.gravity.y,
            self.gravity.z,
        )

        if not all(math.isfinite(value) for value in components):
            raise ValueError(
                "Gravity components must be finite numbers."
            )

        self.bodies: dict[str, PhysicsBody] = {}

    def add_body(
        self,
        obj: WorldObject,
        body: PhysicsBody,
    ) -> None:
        """Registers a physical body for a world object."""

        if obj.object_id in self.bodies:
            raise ValueError("Object already has a physics body.")

        self.bodies[obj.object_id] = body

    def remove_body(self, object_id: str) -> PhysicsBody:
        """Removes a registered physical body."""

        if object_id not in self.bodies:
            raise KeyError(f"Physics body not found: {object_id}")

        return self.bodies.pop(object_id)

    def step(self, world: World, delta_time: float) -> None:
        """Advances registered bodies by one simulation time step."""

        if not math.isfinite(delta_time) or delta_time <= 0:
            raise ValueError(
                "Delta time must be a finite positive number."
            )

        for object_id, body in self.bodies.items():
            obj = world.get_object(object_id)

            if body.is_static:
                body.acceleration = Vector3()
                body.clear_forces()
                continue

            acceleration = body.accumulated_force.scale(
                1.0 / body.mass
            )

            if body.use_gravity:
                acceleration = acceleration + self.gravity

            body.acceleration = acceleration

            # Semi-implicit Euler integration.
            body.velocity = (
                body.velocity + body.acceleration.scale(delta_time)
            )

            obj.transform.position = (
                obj.transform.position
                + body.velocity.scale(delta_time)
            )

            body.clear_forces()
