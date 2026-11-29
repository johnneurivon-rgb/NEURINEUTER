
import pytest

from neurineuter.core.engine import (
    SimulationEngine,
    SimulationStatus,
)


def test_create_simulation():
    engine = SimulationEngine()
    run = engine.create_run("genesis_world")

    assert run.scenario_name == "genesis_world"
    assert run.status == SimulationStatus.CREATED
    assert run.run_id in engine.runs


def test_simulation_lifecycle():
    engine = SimulationEngine()
    run = engine.create_run("genesis_world")

    engine.start_run(run.run_id)
    assert run.status == SimulationStatus.RUNNING

    engine.complete_run(run.run_id)
    assert run.status == SimulationStatus.COMPLETED


def test_failed_simulation():
    engine = SimulationEngine()
    run = engine.create_run("test_world")

    engine.start_run(run.run_id)
    engine.fail_run(run.run_id)

    assert run.status == SimulationStatus.FAILED


def test_empty_scenario_name():
    engine = SimulationEngine()

    with pytest.raises(ValueError):
        engine.create_run("")


def test_unknown_simulation():
    engine = SimulationEngine()

    with pytest.raises(KeyError):
        engine.start_run("unknown-id")
