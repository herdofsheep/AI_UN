"""Police and censorship. RULES.md, Rule 14.

Control makes it less likely that the people rise, and it makes it worse if they do. It is one number for
each region: 0 is the normal police of 1997, and 1, 2 and 3 are a small, a medium and a large policy.
"""

from aiun.world import World

SIZES = ("none", "small", "medium", "large")


def effect(world: World, player: str, what: str) -> float:
    """What control does now to the `chance` or the `size` of an uprising, or to `anger`.

    The rules give one value for each size of the policy. Between two sizes, the value is between them."""
    values, level = world.rules["control"][what], world.players[player]["control"]
    low = min(int(level), len(values) - 2)
    return values[low] + (values[low + 1] - values[low]) * (level - low)


def is_strong(world: World, player: str) -> bool:
    """More than the police that people accept."""
    return effect(world, player, "anger") > 0


def enforce(world: World):
    """Control moves slowly to the size of the policy, up and down, as force does."""
    for me in world.alive:
        policy, level = world.policies_of(me).get(f"{me}: control"), world.players[me]["control"]
        goal = SIZES.index(policy["size"]) if policy else 0
        why = "the policy of control" if policy else "no policy of control"
        world.set(f"players/{me}/control", level + (goal - level) * world.rules["control"]["pace"], why)
