
"""Base architecture for Project Genesis sensors."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from neurineuter.world.vector import Vector3


@dataclass
class SensorConfig:
    """Configuration shared by simulation sensors."""

    name: str
    sensor_type: str
    position: Vector3 = field(default_factory=Vector3)
    enabled: bool = True
    update_rate: float = 1.0
    metadata: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Sensor name cannot be empty.")

        if not self.sensor_type.strip():
            raise ValueError("Sensor type cannot be empty.")

        if self.update_rate <= 0:
            raise ValueError("Sensor update rate must be positive.")


@dataclass
class SensorObservation:
    """A single observation produced by a sensor."""

    sensor_id: str
    sensor_type: str
    timestamp: str
    data: dict[str, object]
    observation_id: str = field(
        default_factory=lambda: str(uuid4())
    )
    metadata: dict[str, object] = field(default_factory=dict)


class BaseSensor(ABC):
    """Abstract foundation for all Project Genesis sensors."""

    def __init__(self, config: SensorConfig) -> None:
        self.config = config
        self.sensor_id = str(uuid4())
        self.observations: list[SensorObservation] = []

    @abstractmethod
    def capture(self) -> SensorObservation:
        """Capture one observation from the simulated environment."""

    def record(
        self,
        data: dict[str, object],
    ) -> SensorObservation:
        """Create and store a timestamped sensor observation."""

        observation = SensorObservation(
            sensor_id=self.sensor_id,
            sensor_type=self.config.sensor_type,
            timestamp=datetime.now(timezone.utc).isoformat(),
            data=data,
            metadata=dict(self.config.metadata),
        )

        self.observations.append(observation)
        return observation

    def clear_observations(self) -> None:
        """Clear previously recorded observations."""
        self.observations.clear()
