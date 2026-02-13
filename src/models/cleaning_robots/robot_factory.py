from src.models.cleaning_robots.base_robot import BaseRobot
from src.models.cleaning_robots.premium_robot import PremiumRobot


def create_robot(robot_type: str):
    if robot_type == "basic":
        return BaseRobot()
    elif robot_type == "premium":
        return PremiumRobot()
    else:
        raise NotImplementedError(
            f"Specified robot type '{robot_type}' not implemented"
        )
