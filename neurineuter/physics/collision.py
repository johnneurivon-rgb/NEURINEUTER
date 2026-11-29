
from dataclasses import dataclass

from neurineuter.physics.collider import BoxCollider
from neurineuter.world.object import WorldObject
from neurineuter.world.world import World


@dataclass(frozen=True)
class Collision:
    """Records a collision between two world objects."""

    first_object_id: str
    second_object_id: str


class CollisionEngine:
    """Detects overlaps between objects in a simulated world."""

    def __init__(self) -> None:
        self.colliders: dict[str, BoxCollider] = {}

    def add_collider(
        self,
        obj: WorldObject,
        collider: BoxCollider | None = None,
    ) -> None:
        """Registers a collider for a world object."""

        if obj.object_id in self.colliders:
            raise ValueError("Object already has a collider.")

        self.colliders[obj.object_id] = (
            collider if collider is not None else BoxCollider()
        )

    def remove_collider(self, object_id: str) -> BoxCollider:
        """Removes a registered collider."""

        if object_id not in self.colliders:
            raise KeyError(f"Collider not found: {object_id}")

        return self.colliders.pop(object_id)

    def detect_collisions(self, world: World) -> list[Collision]:
        """Returns all overlapping pairs of registered world objects."""

        object_ids = sorted(self.colliders)
        collisions: list[Collision] = []

        for index, first_id in enumerate(object_ids):
            first_object = world.get_object(first_id)
            first_collider = self.colliders[first_id]

            for second_id in object_ids[index + 1:]:
                second_object = world.get_object(second_id)
                second_collider = self.colliders[second_id]

                if first_collider.overlaps(
                    first_object,
                    second_object,
                    second_collider,
                ):
                    collisions.append(
                        Collision(
                            first_object_id=first_id,
                            second_object_id=second_id,
                        )
                    )

        return collisions
