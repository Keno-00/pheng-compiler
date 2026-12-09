"""Tests for v1.0.0 DepEd-PhEng curriculum evaluation harness (pheng eval) and RLVR reward API."""

from __future__ import annotations

import json

from pheng_compiler import RewardBreakdown, evaluate_for_training, run_curriculum_benchmark
from pheng_compiler.cli import main as cli_main


def test_evaluate_for_training_rlvr_reward_separates_clean_deped_from_ai_slop() -> None:
    good_pheng = (
        "DepEd English instruction organizes paragraph clarity around four interconnected properties. "
        "The four properties are organization, coherence and cohesion, language use, and mechanics. "
        "In addition, teachers model explicit lexical reiteration so learners track nouns smoothly across sentences. "
        "Consequently, readers evaluate multi-paragraph arguments without unnecessary ambiguity."
    )
    bad_ai = (
        "In today's fast-paced digital age, it is not just about grammar—it is about unlocking a "
        "transformative, holistic journey while allowing learners to thrive effortlessly!"
    )

    rw_good = evaluate_for_training(good_pheng, profile="general", strict=True)
    rw_bad = evaluate_for_training(bad_ai, profile="general", strict=True)

    assert isinstance(rw_good, RewardBreakdown)
    assert rw_good.passed is True
    assert rw_bad.passed is False
    assert rw_good.total_reward >= 0.80
    assert rw_bad.total_reward <= 0.45
    assert rw_good.total_reward > rw_bad.total_reward + 0.35
    assert set(rw_good.pillar_scores.keys()) == {
        "organization",
        "coherence_cohesion",
        "language_use",
        "mechanics",
    }


def test_curriculum_benchmark_and_cli_eval_zero_fp(capsys) -> None:
    report = run_curriculum_benchmark()
    summary = report["summary"]
    assert summary["total_rules"] == 51
    assert summary["human_false_positive_rate"] == 0.0
    assert summary["human_strict_pass_rate"] == 1.0
    assert summary["exemplars_pass_rate"] == 1.0
    assert summary["llm_catch_rate"] == 1.0
    assert summary["mean_human_pheng_alignment"] >= 75.0
    assert summary["mean_human_reward"] > summary["mean_llm_reward"] + 0.40

    rc = cli_main(["eval", "--format", "json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["human_false_positive_rate"] == 0.0

    rc_human = cli_main(["eval", "--format", "human"])
    assert rc_human == 0
    out_human = capsys.readouterr().out
    assert "DepEd-PhEng Curriculum Evaluation Report Card" in out_human
