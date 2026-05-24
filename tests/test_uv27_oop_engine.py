import unittest

from uv27_oop_engine import (
    Choice,
    EmergencyPhase,
    EndingPhase,
    GamePhase,
    Metrics,
    Phase,
    Region,
    RegularPhase,
    StoryEngine,
)


class RegionTests(unittest.TestCase):
    def test_apply_outbreak_updates_region_state(self) -> None:
        region = Region("SE", "서울", 1_000_000, 0.42, 0.16)

        region.apply_outbreak(10_000)

        self.assertEqual(region.last_new_cases, 10_000)
        self.assertEqual(region.last_new_deaths, 60)
        self.assertEqual(region.dead, 60)
        self.assertEqual(region.infected, 9_940)
        self.assertGreater(region.hospital_stress, 0)

    def test_calm_after_vaccine_moves_active_cases_to_recovered(self) -> None:
        region = Region("SE", "서울", 1_000_000, 0.42, 0.16)
        region.apply_outbreak(10_000)
        active_before_vaccine = region.infected

        region.calm_after_vaccine()

        self.assertEqual(region.infected, 0)
        self.assertEqual(region.recovered, active_before_vaccine)
        self.assertEqual(region.last_new_cases, 0)
        self.assertLessEqual(region.hospital_stress, 0.12)


class MetricsTests(unittest.TestCase):
    def test_apply_updates_known_metrics_and_clamps_values(self) -> None:
        metrics = Metrics()

        metrics.apply({"trust": 10, "economy": -80, "collapse": 20, "unknown": 999})

        self.assertEqual(metrics.trust, 75)
        self.assertEqual(metrics.economy, 0)
        self.assertEqual(metrics.collapse, 13)
        self.assertFalse(hasattr(metrics, "unknown"))

    def test_add_background_pressure_uses_low_core_metrics(self) -> None:
        metrics = Metrics(trust=40, economy=45, medical=50)

        metrics.add_background_pressure()

        self.assertGreater(metrics.collapse, 6)


class PhasePolymorphismTests(unittest.TestCase):
    def test_phase_is_abstract(self) -> None:
        with self.assertRaises(TypeError):
            Phase("id", "title", "sub", "brief", "ticker", ["SE"], [], 1000)

    def test_phase_subclasses_calculate_pressure_differently(self) -> None:
        args = ("id", "title", "sub", "brief", "ticker", ["SE"], [], 1000)

        regular = RegularPhase(*args)
        emergency = EmergencyPhase(*args)
        ending = EndingPhase(*args)

        self.assertEqual(regular.case_pressure(), 1000)
        self.assertEqual(emergency.case_pressure(), 1120)
        self.assertEqual(ending.case_pressure(), 720)


class StoryEngineTests(unittest.TestCase):
    def test_start_moves_engine_to_decision_phase(self) -> None:
        engine = StoryEngine()

        state = engine.start()

        self.assertEqual(state["phase"], GamePhase.DECISION.value)
        self.assertEqual(state["eventRegionIds"], engine.current_phase.region_ids)

    def test_choose_records_decision_and_applies_outbreak(self) -> None:
        engine = StoryEngine()
        engine.start()
        choice_id = engine.current_phase.choices[0].id

        state = engine.choose(choice_id)

        self.assertEqual(state["phase"], GamePhase.RESOLVING.value)
        self.assertEqual(len(state["decisions"]), 1)
        self.assertEqual(state["lastChoice"]["id"], choice_id)
        self.assertGreater(state["lastActiveCasesDelta"], 0)
        self.assertTrue(state["changedRegionIds"])

    def test_invalid_choice_raises_value_error(self) -> None:
        engine = StoryEngine()
        engine.start()

        with self.assertRaises(ValueError):
            engine.choose("missing-choice")

    def test_advance_moves_to_next_phase_after_resolving(self) -> None:
        engine = StoryEngine()
        engine.start()
        engine.choose(engine.current_phase.choices[0].id)

        state = engine.advance()

        self.assertEqual(state["phase"], GamePhase.DECISION.value)
        self.assertEqual(state["phaseIndex"], 1)

    def test_ending_choice_finishes_game_and_stabilizes_regions(self) -> None:
        engine = StoryEngine()
        engine.start()
        engine.phase_index = len(engine.phases) - 1
        engine.phase = GamePhase.DECISION
        choice = engine.current_phase.choices[0]

        resolving_state = engine.choose(choice.id)
        ended_state = engine.advance()

        self.assertEqual(resolving_state["ending"]["type"], choice.ending_type)
        self.assertEqual(resolving_state["metrics"]["vaccine"], 100)
        self.assertEqual(ended_state["phase"], GamePhase.ENDED.value)
        self.assertTrue(all(region["infected"] == 0 for region in ended_state["regions"]))


class ChoiceTests(unittest.TestCase):
    def test_choice_affects_checks_tag_membership(self) -> None:
        choice = Choice(
            "id",
            "label",
            "description",
            "effect",
            "cost",
            ["control", "medical"],
            "result",
            "news",
            {},
        )

        self.assertTrue(choice.affects("control"))
        self.assertFalse(choice.affects("trust"))


if __name__ == "__main__":
    unittest.main()
