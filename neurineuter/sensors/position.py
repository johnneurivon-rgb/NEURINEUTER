
"""Position sensor for Project Genesis."""

from neurineuter.sensors.base import BaseSensor, SensorConfig
from neurineuter.world.world import World


class PositionSensor(BaseSensor):
    """Captures the positions of objects in a simulated world."""

    def __init__(
        self,
        config: SensorConfig,
        world: World,
    ) -> None:
        super().__init__(config)
        self.world = world

        if config.sensor_type != "position":
            raise ValueError(
                "PositionSensor requires sensor_type='position'."
            )

    def capture(self):
        """Capture the current position of every world object."""

        if not self.config.enabled:
            raise RuntimeError("Cannot capture with a disabled sensor.")

        objects = []

        for obj in self.world.objects.values():
            position = obj.transform.position

            objects.append({
                "object_id": obj.object_id,
                "name": obj.name,
                "object_type": obj.object_type,
                "position": {
                    "x": position.x,
                    "y": position.y,
                    "z": position.z,
                },
            })

        return self.record({
            "world_name": self.world.name,
            "object_count": len(objects),
            "objects": objects,
        })
