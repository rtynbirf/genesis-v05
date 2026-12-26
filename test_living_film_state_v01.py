#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import copy
import unittest

from living_film_state_v01 import (
    FilmStateError, LivingFilmState, ZERO_HASH, make_event,
)


def history():
    state = LivingFilmState()
    intent = make_event(
        event_id="intent-1", sequence=1, event_type="film.intent",
        entity_id=None, payload={"intent": "A curious child discovers light."},
        causal_parent_ids=[], previous_event_sha256=ZERO_HASH,
    )
    state.apply(intent)
    created = make_event(
        event_id="character-created", sequence=2, event_type="entity.created",
        entity_id="hero", payload={
            "identity": {"name": "Mira", "species": "human", "model_ref": "mira-v1"},
            "state": {"location": "garden", "emotion": "curious", "held_object": "empty"},
        }, causal_parent_ids=["intent-1"], previous_event_sha256=state.head_hash,
    )
    state.apply(created)
    return state


class LivingFilmStateTests(unittest.TestCase):
    def test_creation_and_snapshot_preserve_identity_and_state(self):
        state = history()
        hero = state.snapshot()["entities"]["hero"]
        self.assertEqual(hero["identity"]["name"], "Mira")
        self.assertEqual(hero["state"]["location"], "garden")
        self.assertEqual(hero["revision"], 0)

    def test_causal_transition_changes_state_and_revision(self):
        state = history()
        event = make_event(
            event_id="hero-moves", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 0,
                "state_patch": {"location": "workshop", "held_object": "bubble_wand"},
                "changed_domains": ["blocking", "props"],
            }, causal_parent_ids=["character-created"],
            previous_event_sha256=state.head_hash,
        )
        state.apply(event)
        hero = state.snapshot()["entities"]["hero"]
        self.assertEqual(hero["state"]["location"], "workshop")
        self.assertEqual(hero["revision"], 1)

    def test_identity_cannot_be_mutated_by_transition(self):
        state = history()
        event = make_event(
            event_id="identity-mutation", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 0,
                "state_patch": {"identity": {"name": "Other"}},
                "changed_domains": ["identity"],
            }, causal_parent_ids=["character-created"],
            previous_event_sha256=state.head_hash,
        )
        with self.assertRaisesRegex(FilmStateError, "identity is immutable"):
            state.apply(event)

    def test_missing_causal_parent_is_rejected(self):
        state = LivingFilmState()
        event = make_event(
            event_id="orphan", sequence=1, event_type="entity.created",
            entity_id="hero", payload={"identity": {"name": "Mira"}, "state": {}},
            causal_parent_ids=["missing"], previous_event_sha256=ZERO_HASH,
        )
        with self.assertRaisesRegex(FilmStateError, "causal parent"):
            state.apply(event)

    def test_transition_must_reference_latest_entity_event(self):
        state = history()
        event = make_event(
            event_id="orphan-transition", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 0, "state_patch": {"location": "roof"},
                "changed_domains": ["blocking"],
            }, causal_parent_ids=["intent-1"], previous_event_sha256=state.head_hash,
        )
        with self.assertRaisesRegex(FilmStateError, "latest event"):
            state.apply(event)

    def test_stale_revision_is_rejected(self):
        state = history()
        event = make_event(
            event_id="stale", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 9, "state_patch": {"location": "roof"},
                "changed_domains": ["blocking"],
            }, causal_parent_ids=["character-created"],
            previous_event_sha256=state.head_hash,
        )
        with self.assertRaisesRegex(FilmStateError, "stale entity revision"):
            state.apply(event)

    def test_hash_chain_tampering_is_rejected(self):
        state = history()
        event = make_event(
            event_id="hero-moves", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 0, "state_patch": {"location": "roof"},
                "changed_domains": ["blocking"],
            }, causal_parent_ids=["character-created"],
            previous_event_sha256=state.head_hash,
        )
        tampered = copy.deepcopy(event)
        tampered["payload"]["state_patch"]["location"] = "underwater"
        with self.assertRaisesRegex(FilmStateError, "event_sha256"):
            state.apply(tampered)

    def test_exact_duplicate_event_is_idempotent(self):
        state = history()
        duplicate = state.export_events()[-1]
        before = state.snapshot()
        state.apply(duplicate)
        self.assertEqual(state.snapshot(), before)

    def test_conflicting_duplicate_event_id_is_rejected(self):
        state = history()
        original = state.export_events()[-1]
        conflicting = copy.deepcopy(original)
        conflicting["payload"]["state"]["location"] = "elsewhere"
        import hashlib, json
        body = {k: v for k, v in conflicting.items() if k != "event_sha256"}
        conflicting["event_sha256"] = hashlib.sha256(
            json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        with self.assertRaisesRegex(FilmStateError, "collision"):
            state.apply(conflicting)

    def test_replay_reconstructs_same_projection(self):
        state = history()
        replayed = LivingFilmState.replay(state.export_events())
        self.assertEqual(replayed.snapshot(), state.snapshot())

    def test_invalid_transition_does_not_partially_mutate_state(self):
        state = history()
        before = state.snapshot()
        event = make_event(
            event_id="bad-transition", sequence=3, event_type="entity.transitioned",
            entity_id="hero", payload={
                "expected_revision": 0, "state_patch": {"location": "roof"},
                "changed_domains": [],
            }, causal_parent_ids=["character-created"],
            previous_event_sha256=state.head_hash,
        )
        with self.assertRaises(FilmStateError):
            state.apply(event)
        self.assertEqual(state.snapshot(), before)
        self.assertEqual(len(state.events), 2)

    def test_boolean_sequence_is_rejected_as_not_an_integer_counter(self):
        event = make_event(
            event_id="bad-sequence", sequence=True, event_type="film.intent",
            entity_id=None, payload={"intent": "test"},
            causal_parent_ids=[], previous_event_sha256=ZERO_HASH,
        )
        with self.assertRaisesRegex(FilmStateError, "sequence must be integer"):
            LivingFilmState().apply(event)

    def test_non_object_payload_is_rejected_as_domain_error(self):
        event = make_event(
            event_id="bad-payload", sequence=1, event_type="film.intent",
            entity_id=None, payload=[], causal_parent_ids=[],
            previous_event_sha256=ZERO_HASH,
        )
        with self.assertRaisesRegex(FilmStateError, "payload must be an object"):
            LivingFilmState().apply(event)


if __name__ == "__main__":
    unittest.main()
