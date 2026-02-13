from pydantic import BaseModel


class CleaningOrder(BaseModel):
    """
    Class representing a cleaning order for the robot.

    Attributes
    ----------
    x : int
        Initial x-coordinate of the robot.
    y : int
        Initial y-coordinate of the robot.
    actions : list[str]
        List of actions for the robot to perform, where each action is one of "north", "east", "south" or "west", each followed with the number of steps to perform, e.g., north:2 or east:1.
    """

    x: int
    y: int
    actions: list[str]

    def __init__(self, x: int, y: int, actions: list[str]) -> None:
        super().__init__(
            x=x,
            y=y,
            actions=actions,
        )
        try:
            # Flatten actions for simpler processing
            actions_flatten = []
            for action in actions:
                direction, count = action.split(":")
                actions_flatten.extend([direction] * int(count))
        except Exception:
            print("Exception while processing actions: ", actions)
            raise ValueError(
                f"Error processing actions: {actions}. Ensure they are in the format 'direction:count', e.g., 'north:2'"
            )
        self.actions = actions_flatten
