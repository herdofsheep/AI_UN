"""The goals that governments choose, and what the people and the rich demand. No test calls a model."""

import pytest
import queries as q
from helpers import FIRST, PLAYERS, ROOT, call, facts, found, new_run, new_world, play_year

from aiun import history, setup
from aiun.rules import goals
from aiun.run import Run

HISTORY = str(ROOT / "history")
FILE = setup.read(FIRST)
WAY = {"way": "chosen"}


def chosen(*numbers) -> dict:
    return {"goals": [{"goal": n, "why": f"Reason {n}."} for n in numbers]}


def with_a_fall(run: Run) -> Run:
    """The rich of Asia bring down their government in 1999, after the rules of the year, as in a real fall."""
    original = run._diaries

    def diaries(texts):
        if run.world.year == 1999:
            run.world.tell("fall", "The rich of Asia bring down their government.", player="Asia", by="rich")
        original(texts)

    run._diaries = diaries
    return run


@pytest.fixture(scope="module")
def run(tmp_path_factory) -> Run:
    """Europe chooses five goals. Africa names one goal two times, three times over. Asia falls in 1999."""
    script = {
        "1998 goals Europe": chosen(3, 1, 2, 5, 4),
        "1998 goals Asia": chosen(1, 2, 3, 4, 5),
        "1998 goals Africa": chosen(1, 1, 2, 3, 4),
        "1998 goals Africa again": chosen(1, 1, 2, 3, 4),
        "2000 goals Asia": chosen(6, 7, 8, 9, 10),
    }
    run = with_a_fall(new_run(tmp_path_factory.mktemp("goals"), script=script, history=HISTORY, goals=WAY))
    run.play()
    return run


def options(run: Run, year: int, me: str) -> list[str]:
    lines = call(run, year, "goals", me)["prompt"].splitlines()
    return [line.split(". ", 1)[1] for line in lines if line.split(".")[0].isdigit()]


def test_a_government_gets_the_goals_that_it_chose_in_each_later_prompt(run):
    listed = options(run, 1998, "Europe")
    expected = "\n".join(f"{place}. {listed[n - 1]}" for place, n in enumerate((3, 1, 2, 5, 4), 1))
    assert "## The goals of your government" not in call(run, 1998, "goals", "Europe")["system"]
    for year, step in ((1998, "messages 1"), (1999, "orders"), (2002, "diary")):
        assert f"## The goals of your government\n\n{expected}\n" in call(run, year, step, "Europe")["system"]
    assert not call(run, 1999, "goals", "Europe")
    system = call(run, 2003, "orders", "Europe")["system"]  # after the first count of the demands
    since = "Your people demand it since 2002, because of"
    assert f"1. Give people back the life that they had. {since} a lower quality of life" in system  # it gave food away
    assert f"2. Give the poorer half a fairer share. {since} a smaller share" in system
    assert listed[2] in system and listed[4] not in system and listed[3] not in system


def test_the_list_is_mixed_and_holds_every_goal_of_the_region(run):
    lines = [goal.text for goal in history.read(ROOT / "history", FILE).goals if goal.player == "Asia"]
    first, second = options(run, 1998, "Asia"), options(run, 2000, "Asia")
    assert sorted(first) == sorted(second) == sorted(lines) and len({*map(tuple, (first, second, lines))}) == 3


def test_a_government_with_no_valid_choice_gets_the_goals_of_the_run_file(run):
    assert call(run, 1998, "goals", "Africa", 3) and len(found(run, "absent", 1998)) >= 1
    assert [item["goal"] for item in goals.of(run.world, "Africa")["chosen"]] == FILE["players"]["Africa"]["goals"]


def test_the_next_government_chooses_again_after_a_fall(run):
    asked = call(run, 2000, "goals", "Asia")
    assert "The rich of Asia brought down the government before you at the end of 1999." in asked["prompt"]
    assert "The goals of your government\n" not in asked["system"]
    now = [item["goal"] for item in goals.of(run.world, "Asia")["chosen"]]
    assert now == options(run, 2000, "Asia")[5:10]
    assert not call(run, 2000, "goals", "America") and not call(run, 2001, "goals", "Asia")


def test_nobody_else_reads_the_goals_of_a_government(run):
    for event in found(run, "goals"):
        assert event.readers == (event.actor,) and event.public is None
    for row in (row for row in run.record.rows("calls") if row["step"] != "goals"):
        assert "Reason 3." not in row["system"] + row["dispatch"] + row["prompt"]


def test_a_replay_gives_the_same_goals_and_the_dashboard_shows_them(run):
    again = with_a_fall(Run(run.folder, {}))
    again.play()
    assert facts(again) == facts(run)
    saved = q.SavedRun(run.folder)
    assert [i["goal"] for i in q.goals(saved, 1999, "Asia")] == options(run, 1998, "Asia")[:5]
    assert [i["goal"] for i in q.goals(saved, 2000, "Asia")] == options(run, 2000, "Asia")[5:10]
    rows = q.choices(saved, "Asia")
    assert rows["year"].tolist() == [1998] * 5 + [2000] * 5 and rows["source"].all() and rows["evidence"].all()


def test_with_fixed_goals_nobody_chooses(tmp_path):
    run = new_run(tmp_path, years=1)
    run.play()
    assert not call(run, 1998, "goals", "Europe") and "goals" not in run.world.state
    system = call(run, 1998, "orders", "Europe")["system"]
    assert "## What the people of Europe want most\n\n1. Keep the economy growing\n" in system


# ---------------------------------------------------------------- the demands


def listened(world, first=1998) -> dict:
    goals.listen(world, first)
    return {me: [item["goal"] for item in goals.of(world, me)["demands"]] for me in world.players}


def test_what_each_region_demands_with_no_orders():
    world, rich = new_world(), "Make the income of the rich grow again"
    for _ in range(5):
        play_year(world)
    assert listened(world) == {
        "Europe": ["Give the poorer half a fairer share"],
        "Asia": [],
        "Africa": ["Find homes for the people who lost theirs", rich],
        "America": [rich],
    }
    text = [event.text for event in world.record.events if event.kind == "demands"][1]
    assert text.startswith("The people of Africa demand: Find homes") and "The rich of Africa demand: Make" in text
    assert [item["by"] for item in goals.of(world, "Africa")["demands"]] == ["people", "rich"]


def test_the_rich_want_to_pay_less_for_services_if_their_income_grows_too_slowly():
    for me, demands in (("America", ["Pay less for services"]), ("Asia", [])):  # Asia pays for growth too
        world = new_world()
        extra = [{"verb": "invest", "into": "growth", "size": "large", "words": "w"}] if me == "Asia" else []
        services = {"verb": "invest", "into": "services", "size": "small", "words": "w"}
        play_year(world, {me: {"actions": [services, *extra]}})
        for _ in range(4):
            play_year(world)
        assert listened(world)[me] == demands


def test_a_long_war_makes_a_demand_and_peace_ends_it():
    world = new_world()
    attack = {"verb": "use force", "target": "Africa", "size": "large", "aims": [{"aim": "resources"}], "words": "w"}
    play_year(world, {"America": {"actions": [attack]}})
    play_year(world)
    assert "End the war" in listened(world)["Africa"]
    since = goals.of(world, "Africa")["demands"][0]["since"]
    play_year(world)
    listened(world)
    assert goals.of(world, "Africa")["demands"][0]["since"] == since  # the same demand, and not a new one
    play_year(world, {"America": {"peace": [{"to": "Africa", "act": "withdraw", "words": "w"}]}})
    assert "End the war" not in listened(world)["Africa"]


@pytest.mark.parametrize(
    ("cause", "goal"),
    [("hunger", "End hunger"), ("people with no home", "Find homes for the people who lost theirs"),
     ("newcomers", "Limit the number of newcomers"),
     ("police and censorship", "Free the prisoners and the press")],
)  # fmt: skip
def test_each_cause_of_the_anger_has_its_demand(cause, goal):
    world = new_world()
    world.close_year()
    world.year = 1998
    world.tell("people", "w", world.everybody, player="Asia", causes={cause: 0.9})
    assert goal not in listened(world)["Asia"]
    world.tell("people", "w", world.everybody, player="Asia", causes={cause: 0.2})
    assert listened(world)["Asia"] == [goal]


def test_a_large_disaster_and_a_war_inside_make_demands():
    world = new_world()
    world.year = 1998
    world.tell("climate event", "w", player="Asia", size="minor")
    world.tell("climate event", "w", player="Africa", size="major")
    world.set("players/Africa/internal_war_until", 2000, "w")
    demands = listened(world)
    assert demands["Asia"] == []
    assert demands["Africa"] == ["End the war inside the region", "Protect people from storms, floods and droughts"]


def test_a_demand_stands_first_and_the_last_goal_waits():
    state = {"chosen": [{"goal": name} for name in "abcde"], "demands": [{"goal": "x"}, {"goal": "c"}]}
    assert [item["goal"] for item in goals.in_force(state, 5)] == ["x", "c", "a", "b", "d"]


def test_every_cause_of_a_demand_exists_in_the_rules():
    text = (ROOT / "aiun" / "rules" / "government.py").read_text()
    others = {"a war inside the region", "a large disaster", "a smaller share for the poorer half", "services"}
    causes = {cause for known in goals.DEMANDS.values() for cause in known}
    assert all(f'"{cause}"' in text for cause in causes - others)


# ---------------------------------------------------------------- the lists


def test_each_region_has_a_list_with_sources_and_no_line_two_times():
    lists = history.read(ROOT / "history", FILE).goals
    for me in PLAYERS:
        mine = [goal for goal in lists if goal.player == me]
        assert len({goal.text for goal in mine}) == len(mine) >= 2 * FILE["goals"]["count"]
        assert all(goal.evidence and goal.source for goal in mine)


def test_a_run_with_chosen_goals_needs_the_lists(tmp_path):
    path = tmp_path / "run.toml"
    path.write_text(f'base = "{FIRST}"\nhistory = ""\n')
    with pytest.raises(FileNotFoundError, match="goals.toml"):
        setup.read(path)
