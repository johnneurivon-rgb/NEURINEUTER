from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Vector3:
    """Represents a point or direction in 3D space."""

    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def magnitude(self) -> float:
        return math.sqrt(
            self.x**2 + self.y**2 + self.z**2
        )

    def distance_to(self, other: "Vector3") -> float:
        return math.sqrt(
            (self.x - other.x) ** 2
            + (self.y - other.y) ** 2
            + (self.z - other.z) ** 2
        )

    def __add__(self, other: "Vector3") -> "Vector3":
        return Vector3(
            self.x + other.x,
            self.y + other.y,
            self.z + other.z,
        )

    def __sub__(self, other: "Vector3") -> "Vector3":
        return Vector3(
            self.x - other.x,
            self.y - other.y,
            self.z - other.z,
        )

    def scale(self, factor: float) -> "Vector3":
        return Vector3(
            self.x * factor,
            self.y * factor,
            self.z * factor,
        )