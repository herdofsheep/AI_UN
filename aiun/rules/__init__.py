"""The rules of the world. docs/MVP/RULES.md gives the reasons.

A year has three parts for the rules:

1. `settle`: what follows from the sealed replies alone, and the draws for the weather.
2. The referee reads the orders and decides what takes place.
3. `apply`: RULES.md, "The order of events in a year".
"""

from aiun.rules import actions, agreements, climate, force, ledger, people
from aiun.rules.turn import Turn
from aiun.world import World


def settle(world: World, turn: Turn):
    agreements.settle(world, turn)
    people.answer_groups(world, turn)
    climate.draw(world, turn)
    force.list_deliveries(world, turn)


def apply(world: World, turn: Turn):
    turn.military = {name: player["military"] for name, player in world.players.items()}
    # 1. What took place, access to each route, clashes and active wars.
    actions.record_rulings(world, turn)
    actions.record_entries(world, turn)
    force.deliver(world, turn)
    force.resolve(world, turn)
    # 2. Land, military levels, projects and costs.
    actions.apply_orders(world, turn)
    agreements.complete_projects(world, turn)
    # 3. Population, then the losses from attacks, wars and the climate.
    ledger.grow_population(world)
    force.nuclear_attack(world, turn)
    force.damage(world, turn)
    people.damage_inside(world, turn)
    climate.strike(world, turn)
    # 4. Food, after the losses, and the moves.
    supply = ledger.supply_food(world, turn)
    people.move(world, turn)
    ledger.share_food(world, turn, supply)
    # 5. Hunger and new wars inside regions.
    people.hunger(world, turn)
    people.wars_inside(world, turn)
    # 6. The ledger, the promises and the temperature.
    ledger.close(world, turn)
    agreements.check_promises(world)
    world.close_year()
