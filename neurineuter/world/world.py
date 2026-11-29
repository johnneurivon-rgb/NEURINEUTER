from dataclasses import dataclass, field

from neurineuter.world.object import WorldObject


@dataclass
class World:
    """A simulated environment containing world objects."""

    name: str
    objects: dict[str, WorldObject] = field(default_factory=dict)

    def add_object(self, obj: WorldObject) -> None:
        if obj.object_id in self.objects:
            raise ValueError("Object already exists in this world.")

        self.objects[obj.object_id] = obj

    def remove_object(self, object_id: str) -> WorldObject:
        if object_id not in self.objects:
            raise KeyError(f"Object not found: {object_id}")

        return self.objects.pop(object_id)

    def get_object(self, object_id: str) -> WorldObject:
        if object_id not in self.objects:
            raise KeyError(f"Object not found: {object_id}")

        return self.objects[object_id]

    def object_count(self) -> int:
        return len(self.objects)