
import pytest

from neurineuter.scenarios.scenario import Scenario, ScenarioObject
from neurineuter.scenarios.manager import ScenarioManager
from neurineuter.world.vector import Vector3


def create_sample_scenario():
    scenario = Scenario(
        name="African_Urban_Road",
        description="A basic simulated urban road.",
    )

    scenario.add_object(
        ScenarioObject(
            name="Building_01",
            object_type="building",
            position=Vector3(10, 5, 0),
        )
    )

    scenario.add_object(
        ScenarioObject(
            name="Vehicle_01",
            object_type="vehicle",
            position=Vector3(2, 0, 0),
        )
    )

    return scenario


def test_create_scenario():
    scenario = Scenario(name="Test_Scenario")

    assert scenario.name == "Test_Scenario"
    assert scenario.object_count() == 0


def test_add_scenario_object():
    scenario = create_sample_scenario()

    assert scenario.object_count() == 2


def test_duplicate_scenario_object_rejected():
    scenario = Scenario(name="Test")

    scenario.add_object(ScenarioObject(name="Car"))

    with pytest.raises(ValueError):
        scenario.add_object(ScenarioObject(name="Car"))


def test_empty_scenario_name_rejected():
    with pytest.raises(ValueError):
        Scenario(name=" ")


def test_invalid_object_position_rejected():
    with pytest.raises(ValueError):
        ScenarioObject(
            name="Invalid",
            position=Vector3(float("nan"), 0, 0),
        )


def test_register_scenario():
    manager = ScenarioManager()
    scenario = create_sample_scenario()

    manager.register_scenario(scenario)

    assert manager.get_scenario(scenario.name) is scenario


def test_duplicate_scenario_registration_rejected():
    manager = ScenarioManager()
    scenario = create_sample_scenario()

    manager.register_scenario(scenario)

    with pytest.raises(ValueError):
        manager.register_scenario(scenario)


def test_build_world_from_scenario():
    manager = ScenarioManager()
    scenario = create_sample_scenario()

    manager.register_scenario(scenario)
    world = manager.build_world(scenario.name)

    assert world.name == scenario.name
    assert world.object_count() == 2


def test_built_objects_have_correct_positions():
    manager = ScenarioManager()
    scenario = create_sample_scenario()

    manager.register_scenario(scenario)
    world = manager.build_world(scenario.name)

    building = next(
        obj for obj in world.objects.values()
        if obj.name == "Building_01"
    )

    assert building.transform.position == Vector3(10, 5, 0)


def test_missing_scenario_rejected():
    manager = ScenarioManager()

    with pytest.raises(KeyError):
        manager.get_scenario("Unknown")


def test_building_same_scenario_twice_rejected():
    manager = ScenarioManager()
    scenario = create_sample_scenario()

    manager.register_scenario(scenario)
    manager.build_world(scenario.name)

    with pytest.raises(ValueError):
        manager.build_world(scenario.name)
