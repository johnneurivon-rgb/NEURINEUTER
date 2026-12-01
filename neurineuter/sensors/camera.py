"""Camera sensor model for Project Genesis."""

from math import isfinite

from neurineuter.sensors.base import (
    BaseSensor,
    SensorConfig,
    SensorObservation,
)
from neurineuter.world.vector import Vector3


class CameraSensor(BaseSensor):
    """Represents a simulated camera and records its configuration."""

    def __init__(
        self,
        config: SensorConfig,
        width: int = 640,
        height: int = 480,
        field_of_view: float = 90.0,
        near_clip: float = 0.1,
        far_clip: float = 1000.0,
        rotation: Vector3 | None = None,
    ) -> None:
        super().__init__(config)

        if config.sensor_type != "camera":
            raise ValueError(
                "CameraSensor requires sensor_type='camera'."
            )

        if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
            raise ValueError("Camera width must be a positive integer.")

        if isinstance(height, bool) or not isinstance(height, int) or height <= 0:
            raise ValueError("Camera height must be a positive integer.")

        if not isfinite(field_of_view) or not 0 < field_of_view < 180:
            raise ValueError("Field of view must be between 0 and 180 degrees.")

        if not isfinite(near_clip) or near_clip <= 0:
            raise ValueError("Near clipping distance must be positive.")

        if not isfinite(far_clip) or far_clip <= near_clip:
            raise ValueError("Far clipping distance must be greater than near clipping distance.")

        self.width = width
        self.height = height
        self.field_of_view = float(field_of_view)
        self.near_clip = float(near_clip)
        self.far_clip = float(far_clip)
        self.rotation = rotation if rotation is not None else Vector3()

    def capture(self) -> SensorObservation:
        """Record camera configuration without rendering an image."""

        if not self.config.enabled:
            raise RuntimeError("Cannot capture with a disabled camera.")

        position = self.config.position

        return self.record({
            "camera_name": self.config.name,
            "resolution": {
                "width": self.width,
                "height": self.height,
            },
            "field_of_view": self.field_of_view,
            "position": {
                "x": position.x,
                "y": position.y,
                "z": position.z,
            },
            "rotation": {
                "x": self.rotation.x,
                "y": self.rotation.y,
                "z": self.rotation.z,
            },
            "near_clip": self.near_clip,
            "far_clip": self.far_clip,
            "image_generated": False,
            "render_status": "not_rendered",
        })
