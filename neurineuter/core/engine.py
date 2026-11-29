
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class SimulationStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SimulationRun:
    run_id: str = field(default_factory=lambda: str(uuid4()))
    scenario_name: str = "default"
    status: SimulationStatus = SimulationStatus.CREATED
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )


class SimulationEngine:
    """Initial controller for Neurineuter simulation runs."""

    def __init__(self):
        self.runs: dict[str, SimulationRun] = {}

    def create_run(self, scenario_name: str) -> SimulationRun:
        if not scenario_name.strip():
            raise ValueError("Scenario name cannot be empty.")

        run = SimulationRun(scenario_name=scenario_name)
        self.runs[run.run_id] = run
        return run

    def start_run(self, run_id: str) -> SimulationRun:
        run = self._get_run(run_id)

        if run.status != SimulationStatus.CREATED:
            raise ValueError("Only newly created runs can be started.")

        run.status = SimulationStatus.RUNNING
        return run

    def complete_run(self, run_id: str) -> SimulationRun:
        run = self._get_run(run_id)

        if run.status != SimulationStatus.RUNNING:
            raise ValueError("Only running simulations can be completed.")

        run.status = SimulationStatus.COMPLETED
        return run

    def fail_run(self, run_id: str) -> SimulationRun:
        run = self._get_run(run_id)

        if run.status != SimulationStatus.RUNNING:
            raise ValueError("Only running simulations can be failed.")

        run.status = SimulationStatus.FAILED
        return run

    def _get_run(self, run_id: str) -> SimulationRun:
        if run_id not in self.runs:
            raise KeyError(f"Simulation run not found: {run_id}")

        return self.runs[run_id]
