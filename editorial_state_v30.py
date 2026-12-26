#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS 3.0 — Editorial State (OTIO-compatible timing model).

Executable editorial model: clips, tracks, transitions, frame ranges.
Change of one clip duration shifts all later clips on the same track
and produces an ImpactReport for dependent media artifacts.

Does not depend on OpenTimelineIO package — pure data model that can
serialize to / from OTIO JSON later. No media bytes owned here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional


class TrackKind(str, Enum):
    VIDEO = "video"
    AUDIO = "audio"
    DIALOGUE = "dialogue"
    MUSIC = "music"
    SFX = "sfx"
    MARKER = "marker"


class TransitionKind(str, Enum):
    CUT = "cut"
    DISSOLVE = "dissolve"
    FADE = "fade"
    WIPE = "wipe"
    AUDIO_CROSSFADE = "audio_crossfade"


@dataclass
class TimeRange:
    start_frame: int
    duration_frames: int

    def end_frame(self) -> int:
        return self.start_frame + self.duration_frames

    def shift(self, delta: int) -> "TimeRange":
        return TimeRange(self.start_frame + delta, self.duration_frames)

    def resize(self, new_duration: int) -> "TimeRange":
        if new_duration < 1:
            raise ValueError("duration must be >= 1")
        return TimeRange(self.start_frame, new_duration)


@dataclass
class Clip:
    clip_id: str
    shot_ref: str                 # links to Living Film Model shot
    media_ref: Optional[str]      # artifact_id when media exists
    source_range: TimeRange       # portion of source media
    timeline_range: TimeRange     # placement on track
    metadata: dict[str, Any] = field(default_factory=dict)

    def fingerprint(self) -> str:
        payload = {
            "clip_id": self.clip_id,
            "shot_ref": self.shot_ref,
            "media_ref": self.media_ref,
            "source": asdict(self.source_range),
            "timeline": asdict(self.timeline_range),
            "metadata": self.metadata,
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class Transition:
    transition_id: str
    kind: TransitionKind
    in_clip_id: str
    out_clip_id: str
    duration_frames: int


@dataclass
class Track:
    track_id: str
    kind: TrackKind
    clips: list[Clip] = field(default_factory=list)
    transitions: list[Transition] = field(default_factory=list)


@dataclass
class EditorialImpact:
    retimed_clips: list[str]
    shifted_clips: list[str]
    invalidated_media: list[str]   # media_refs that need re-check / re-render
    reasons: dict[str, str]


class EditorialState:
    """Story Reel / Edit as data. Deterministic retiming."""

    def __init__(self, fps: int = 24, name: str = "main_edit") -> None:
        if fps < 1:
            raise ValueError("fps must be >= 1")
        self.fps = fps
        self.name = name
        self.tracks: dict[str, Track] = {}
        self._revision = 0
        self._chain_hash = "GENESIS-EDIT-0"

    # ------------------------------------------------------------------ build

    def add_track(self, track_id: str, kind: TrackKind) -> Track:
        if track_id in self.tracks:
            raise ValueError(f"track exists: {track_id}")
        t = Track(track_id=track_id, kind=kind)
        self.tracks[track_id] = t
        self._bump(f"add_track:{track_id}")
        return t

    def append_clip(self, track_id: str, clip: Clip) -> None:
        track = self._track(track_id)
        if any(c.clip_id == clip.clip_id for c in track.clips):
            raise ValueError(f"clip exists: {clip.clip_id}")
        # place after last clip if start not explicitly set beyond
        if track.clips:
            last_end = max(c.timeline_range.end_frame() for c in track.clips)
            if clip.timeline_range.start_frame < last_end:
                # allow intentional overlap only if transition will be declared;
                # for append we require non-decreasing order
                raise ValueError(
                    f"clip {clip.clip_id} overlaps or precedes last clip on {track_id}"
                )
        track.clips.append(clip)
        track.clips.sort(key=lambda c: c.timeline_range.start_frame)
        self._bump(f"append:{clip.clip_id}")

    def add_transition(self, track_id: str, transition: Transition) -> None:
        track = self._track(track_id)
        ids = {c.clip_id for c in track.clips}
        if transition.in_clip_id not in ids or transition.out_clip_id not in ids:
            raise ValueError("transition references unknown clips")
        track.transitions.append(transition)
        self._bump(f"transition:{transition.transition_id}")

    # ------------------------------------------------------------------ retime

    def retime_clip(
        self,
        track_id: str,
        clip_id: str,
        new_duration_frames: int,
    ) -> EditorialImpact:
        """Change duration of a clip; shift all later clips on the same track."""
        track = self._track(track_id)
        idx = next((i for i, c in enumerate(track.clips) if c.clip_id == clip_id), None)
        if idx is None:
            raise ValueError(f"clip not found: {clip_id}")

        clip = track.clips[idx]
        old_dur = clip.timeline_range.duration_frames
        delta = new_duration_frames - old_dur
        if delta == 0:
            return EditorialImpact([], [], [], {})

        # resize target
        track.clips[idx] = Clip(
            clip_id=clip.clip_id,
            shot_ref=clip.shot_ref,
            media_ref=clip.media_ref,
            source_range=clip.source_range,
            timeline_range=clip.timeline_range.resize(new_duration_frames),
            metadata=dict(clip.metadata),
        )

        retimed = [clip_id]
        shifted: list[str] = []
        invalidated: list[str] = []
        reasons: dict[str, str] = {clip_id: f"duration {old_dur} -> {new_duration_frames}"}

        if clip.media_ref:
            invalidated.append(clip.media_ref)
            reasons[clip.media_ref] = "source duration changed"

        # shift all subsequent clips
        for j in range(idx + 1, len(track.clips)):
            c = track.clips[j]
            new_tr = c.timeline_range.shift(delta)
            track.clips[j] = Clip(
                clip_id=c.clip_id,
                shot_ref=c.shot_ref,
                media_ref=c.media_ref,
                source_range=c.source_range,
                timeline_range=new_tr,
                metadata=dict(c.metadata),
            )
            shifted.append(c.clip_id)
            reasons[c.clip_id] = f"shifted by {delta} frames"
            # media itself may still be valid; timing relative to edit changed
            # caller decides whether to invalidate render packages

        self._bump(f"retime:{clip_id}:{delta}")
        return EditorialImpact(
            retimed_clips=retimed,
            shifted_clips=shifted,
            invalidated_media=invalidated,
            reasons=reasons,
        )

    def total_duration_frames(self) -> int:
        if not self.tracks:
            return 0
        ends = []
        for t in self.tracks.values():
            if t.clips:
                ends.append(max(c.timeline_range.end_frame() for c in t.clips))
        return max(ends) if ends else 0

    def duration_seconds(self) -> float:
        return self.total_duration_frames() / float(self.fps)

    def clip_at(self, track_id: str, frame: int) -> Optional[Clip]:
        track = self._track(track_id)
        for c in track.clips:
            tr = c.timeline_range
            if tr.start_frame <= frame < tr.end_frame():
                return c
        return None

    def to_otio_like(self) -> dict[str, Any]:
        """Minimal OTIO-shaped dict for interchange."""
        return {
            "OTIO_SCHEMA": "Timeline.1",
            "name": self.name,
            "global_start_time": {"value": 0, "rate": self.fps},
            "tracks": [
                {
                    "OTIO_SCHEMA": "Track.1",
                    "name": t.track_id,
                    "kind": t.kind.value,
                    "children": [
                        {
                            "OTIO_SCHEMA": "Clip.1",
                            "name": c.clip_id,
                            "source_range": {
                                "start_time": {"value": c.source_range.start_frame, "rate": self.fps},
                                "duration": {"value": c.source_range.duration_frames, "rate": self.fps},
                            },
                            "metadata": {
                                "shot_ref": c.shot_ref,
                                "media_ref": c.media_ref,
                                **c.metadata,
                            },
                        }
                        for c in t.clips
                    ],
                }
                for t in self.tracks.values()
            ],
            "metadata": {
                "genesis_schema": "GENESIS-EDIT-3.0",
                "revision": self._revision,
                "chain_hash": self._chain_hash,
            },
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": "GENESIS-EDIT-3.0",
            "name": self.name,
            "fps": self.fps,
            "revision": self._revision,
            "chain_hash": self._chain_hash,
            "total_frames": self.total_duration_frames(),
            "tracks": {
                tid: {
                    "kind": t.kind.value,
                    "clips": [
                        {
                            "clip_id": c.clip_id,
                            "shot_ref": c.shot_ref,
                            "media_ref": c.media_ref,
                            "timeline": asdict(c.timeline_range),
                            "source": asdict(c.source_range),
                            "fingerprint": c.fingerprint(),
                        }
                        for c in t.clips
                    ],
                    "transitions": [asdict(tr) for tr in t.transitions],
                }
                for tid, t in sorted(self.tracks.items())
            },
        }

    # ------------------------------------------------------------------ internal

    def _track(self, track_id: str) -> Track:
        if track_id not in self.tracks:
            raise ValueError(f"unknown track: {track_id}")
        return self.tracks[track_id]

    def _bump(self, reason: str) -> None:
        self._revision += 1
        self._chain_hash = hashlib.sha256(
            f"{self._chain_hash}|{self._revision}|{reason}".encode("utf-8")
        ).hexdigest()
