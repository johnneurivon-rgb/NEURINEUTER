from neurineuter.world.world import World


class WorldManager:
    """Manages multiple simulated environments."""

    def __init__(self) -> None:
        self.worlds: dict[str, World] = {}

    def create_world(self, name: str) -> World:
        if not name.strip():
            raise ValueError("World name cannot be empty.")

        if name in self.worlds:
            raise ValueError(f"World already exists: {name}")

        world = World(name=name)
        self.worlds[name] = world
        return world

    def get_world(self, name: str) -> World:
        if name not in self.worlds:
            raise KeyError(f"World not found: {name}")

        return self.worlds[name]

    def remove_world(self, name: str) -> World:
        if name not in self.worlds:
            raise KeyError(f"World not found: {name}")

        return self.worlds.pop(name)