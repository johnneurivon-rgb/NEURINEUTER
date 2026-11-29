
from dataclasses import dataclass, field
import math

from neurineuter.world.vector import Vector3


@dataclass
class ScenarioObject:
    """Describes an object that should exist in a scenario."""

    name: str
    object_type: str = "generic"
    position: Vector3 = field(default_factory=Vector3)
    metadata: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Scenario object name cannot be empty.")

        components = (
            self.position.x,
            self.position.y,
            self.position.z,
        )

        if not all(math.isfinite(value) for value in components):
            raise ValueError("Object position must contain finite values.")


@dataclass
class Scenario:
    """Defines a repeatable simulated situation."""

    name: str
    description: str = ""
    objects: list[ScenarioObject] = field(default_factory=list)
    settings: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Scenario name cannot be empty.")

        self.validate_objects()

    def add_object(self, obj: ScenarioObject) -> None:
        """Adds an object to the scenario."""

        if any(existing.name == obj.name for existing in self.objects):
            raise ValueError(
                f"Scenario object already exists: {obj.name}"
            )

        self.objects.append(obj)

    def validate_objects(self) -> None:
        """Checks that scenario object names are unique."""

        names = [obj.name for obj in self.objects]

        if len(names) != len(set(names)):
            raise ValueError(
                "Scenario cannot contain duplicate object names."
            )

    def object_count(self) -> int:
        """Returns the number of objects in the scenario."""

        return len(self.objects)
