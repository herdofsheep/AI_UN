"""The rules of the world. docs/RULES.md gives the reasons.

A year has three parts for the rules:

1. `settle`: what follows from the sealed replies alone, and the draws for the weather.
2. The referee reads the orders and decides what takes place.
3. `apply`: RULES.md, "The order of events in a year".
"""

from aiun.rules import (
    actions,
    agreements,
    births,
    climate,
    control,
    deals,
    debts,
    force,
    government,
    ledger,
    made,
    people,
    policies,
    powers,
    war,
)
from aiun.rules.turn import Turn
from aiun.world import World


def settle(world: World, turn: Turn):
    powers.ask_the_people(world, turn)
    agreements.settle(world, turn)
    people.answer_groups(world, turn)
    climate.draw(world, turn)
    force.list_deliveries(world, turn)


def apply(world: World, turn: Turn):
    # 1. What took place, the rules that the referee made, access to each route, clashes and wars.
    actions.record_rulings(world, turn)
    actions.record_entries(world, turn)
    made.record(world, turn)
    policies.stop(world, turn)
    force.deliver(world, turn)
    force.resolve(world, turn)
    # 2. New orders, then every standing policy and every use of a made rule.
    actions.apply_orders(world, turn)
    policies.apply(world, turn)
    made.apply(world, turn)
    debts.pay(world, turn)
    deals.pay(world, turn)
    policies.complete_projects(world, turn)
    # 3. Births, then the losses from attacks, wars and the climate.
    births.grow(world)
    force.nuclear_attack(world, turn)
    war.damage(world, turn)
    people.damage_inside(world, turn)
    climate.strike(world, turn)
    # 4. Food, after the losses, and the moves.
    supply = ledger.supply_food(world, turn)
    people.move(world, turn)
    people.settle(world, turn)
    people.shelter(world)
    ledger.share_food(world, turn, supply)
    # 5. Hunger, new wars inside regions, and the deaths of the year.
    people.find_homes(world)
    people.die_without_a_place(world, turn)
    people.hunger(world, turn)
    people.close_camps(world)
    people.wars_inside(world, turn)
    people.bury(world, turn)
    # 6. The ledger, who wins a war, what the winners hold, and what the people think of it all.
    war.collect(world, turn)
    ledger.close(world, turn)
    births.school(world, turn)
    war.decide(world, turn)
    war.hold(world, turn)
    war.arm(world)
    control.enforce(world)
    government.judge(world, turn)
    people.end_wars(world)
    government.start_work(world)
    agreements.check_promises(world)
    world.close_year()
