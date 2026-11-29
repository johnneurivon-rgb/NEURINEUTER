
from neurineuter.scenarios.scenario import Scenario
from neurineuter.world.manager import WorldManager
from neurineuter.world.object import WorldObject
from neurineuter.world.world import World


class ScenarioManager:
    """Manages and builds reusable simulation scenarios."""

    def __init__(self) -> None:
        self.scenarios: dict[str, Scenario] = {}
        self.world_manager = WorldManager()

    def register_scenario(self, scenario: Scenario) -> None:
        """Registers a scenario for later use."""

        if scenario.name in self.scenarios:
            raise ValueError(
                f"Scenario already exists: {scenario.name}"
            )

        scenario.validate_objects()
        self.scenarios[scenario.name] = scenario

    def get_scenario(self, name: str) -> Scenario:
        """Retrieves a registered scenario."""

        if name not in self.scenarios:
            raise KeyError(f"Scenario not found: {name}")

        return self.scenarios[name]

    def build_world(self, scenario_name: str) -> World:
        """Creates a world from a registered scenario."""

        scenario = self.get_scenario(scenario_name)

        world = self.world_manager.create_world(scenario.name)

        for scenario_object in scenario.objects:
            obj = WorldObject(
                name=scenario_object.name,
                object_type=scenario_object.object_type,
                metadata=dict(scenario_object.metadata),
            )

            obj.transform.position = scenario_object.position

            world.add_object(obj)

        return world
