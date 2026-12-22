"""The dish options, in plain code.

One batch is the same prompt at several seeds, and the judge's first PASS is
the dish. What makes that true is code, so it is checked with a fake
generator and a fake judge: the seeds a batch gets, when the batches run out,
and that the review stops at the first PASS.
"""

import asyncio
from types import SimpleNamespace

from pipeline import agent, gpu_tools, settings
from pipeline.gpu_tools import generate_dish
from pipeline.recipe_card import Card, Dish, gate_speech


def ctx(card: Card) -> SimpleNamespace:
    """What a tool reads from its RunContext: the Card, and a usage to count tokens in."""
    return SimpleNamespace(deps=card, usage=None)


def card_with_dishes(record: dict, plan, media_dir, count: int) -> Card:
    """A card with `count` rendered options of one batch, none reviewed."""
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    for seed in card.next_seeds(count):
        card.dishes.append(
            Dish(path=f"media/dish_seed{seed}.png", prompt=card.dish_prompt, seed=seed, batch=1)
        )
    return card


def first_seeds() -> list[int]:
    return [settings.DISH_SEED + i for i in range(settings.DISH_OPTIONS)]


# --- generating a batch --------------------------------------------------------------------


def test_a_batch_is_one_prompt_at_consecutive_seeds(
    record, plan, prompt, warm_endpoint, generator, media_dir
):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)

    paths = generate_dish(ctx(card))

    assert len(paths) == settings.DISH_OPTIONS
    assert [dish.seed for dish in card.dishes] == first_seeds()
    assert {dish.batch for dish in card.dishes} == {1} and card.dish_batches == 1
    assert generator.renders == [(prompt, seed) for seed in first_seeds()]
    # every option carries what a resume and a p95 need: its fingerprint and its render time
    assert all(len(dish.sha256) == 64 and dish.gen_s is not None for dish in card.dishes)


def test_the_two_negative_layers_reach_the_server_joined(
    record, plan, warm_endpoint, generator, media_dir
):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)

    generate_dish(ctx(card))

    # the series rules (settings) + this dish's own confusions (the planner)
    negatives = generator.last.kwargs["negative_prompt"]
    assert negatives == f"{settings.DISH_NEGATIVE_PROMPT}, pine branches"


def test_a_retry_batch_is_the_same_prompt_at_new_seeds(
    record, plan, prompt, warm_endpoint, generator, media_dir
):
    """The canon is the contract: a retry samples again, it never rewrites the prompt."""
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)

    generate_dish(ctx(card))
    generate_dish(ctx(card))

    n = settings.DISH_OPTIONS
    assert card.dish_batches == 2
    assert [dish.seed for dish in card.dishes[n:]] == [
        settings.DISH_SEED + n + i for i in range(n)
    ]
    assert {dish.batch for dish in card.dishes[n:]} == {2}
    assert {dish.prompt for dish in card.dishes} == {prompt}
    second = [settings.DISH_SEED + n + i for i in range(n)]
    assert generator.renders == [(prompt, seed) for seed in first_seeds() + second]


def test_without_a_plan_nothing_is_rendered(record, prompt, warm_endpoint, generator, media_dir):
    card = Card(record=record, run_id="test", media_dir=media_dir)

    answer = generate_dish(ctx(card))

    assert answer == "Stop: the prompts aren't written yet. Call plan_recipe first."
    assert generator.renders == []


def test_no_batch_beyond_the_limit(record, plan, warm_endpoint, generator, media_dir):
    card = Card(record=record, run_id="test", plan=plan, media_dir=media_dir)
    while card.dish_batches < card.max_dish_batches:
        generate_dish(ctx(card))
    renders = len(generator.renders)

    answer = generate_dish(ctx(card))

    assert answer.startswith("Stop: no dish batches left")
    assert len(generator.renders) == renders  # refused before anything is rendered


# --- reviewing a batch ---------------------------------------------------------------------


def test_the_review_stops_at_the_first_pass(record, plan, media_dir, scripted_judge):
    card = card_with_dishes(record, plan, media_dir, count=4)
    paths = [dish.path for dish in card.dishes]
    judge = scripted_judge("RETRY", "RETRY", "PASS", "PASS")

    result = asyncio.run(agent.review_dish(ctx(card)))

    assert judge.calls == paths[:3]  # the option after the PASS is never sent
    assert result["passed"] == paths[2]
    assert [(r["seed"], r["verdict"]) for r in result["reviews"]] == [
        (7, "RETRY"),
        (8, "RETRY"),
        (9, "PASS"),
    ]
    assert paths[3] not in card.reviews
    assert gate_speech(card) is None  # the PASS opens the gate to the voice


def test_once_a_dish_passed_the_judge_is_not_asked_again(record, plan, media_dir, scripted_judge):
    card = card_with_dishes(record, plan, media_dir, count=4)
    judge = scripted_judge("RETRY", "PASS")
    asyncio.run(agent.review_dish(ctx(card)))
    calls = len(judge.calls)

    again = asyncio.run(agent.review_dish(ctx(card)))

    assert len(judge.calls) == calls and again["reviews"] == []
    assert again["passed"] == card.dishes[1].path


def test_an_option_can_be_reviewed_on_request_once(record, plan, media_dir, scripted_judge):
    card = card_with_dishes(record, plan, media_dir, count=4)
    paths = [dish.path for dish in card.dishes]
    judge = scripted_judge("RETRY", "PASS", "PASS")
    asyncio.run(agent.review_dish(ctx(card)))
    assert paths[2] not in card.reviews  # the review stopped at the first PASS

    one = asyncio.run(agent.review_dish(ctx(card), paths[2]))  # on request

    assert judge.calls == paths[:3]
    assert one["reviews"] == [
        {"path": paths[2], "seed": 9, "verdict": "PASS", "problems": [], "fix": "",
         "garnish_notes": []}
    ]
    assert one["passed"] == paths[1]  # the first PASS stays the dish

    asyncio.run(agent.review_dish(ctx(card), paths[2]))  # asked twice, judged once
    assert judge.calls == paths[:3]


def test_a_path_the_run_never_made_is_refused(record, plan, media_dir, scripted_judge):
    card = card_with_dishes(record, plan, media_dir, count=2)
    judge = scripted_judge()

    answer = asyncio.run(agent.review_dish(ctx(card), "media/somewhere-else.png"))

    assert answer == "Stop: pass one of the paths generate_dish returned."
    assert judge.calls == []


def test_without_a_pass_every_option_is_reviewed_and_the_voice_stays_gated(
    record, plan, media_dir, scripted_judge
):
    card = card_with_dishes(record, plan, media_dir, count=3)
    judge = scripted_judge("RETRY", "RETRY", "RETRY")

    result = asyncio.run(agent.review_dish(ctx(card)))

    assert judge.calls == [dish.path for dish in card.dishes]
    assert result["passed"] is None and len(card.reviews) == 3
    assert gate_speech(card)
