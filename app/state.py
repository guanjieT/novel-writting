from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class NovelTask:
    task_type: str
    novel_id: str
    user_goal: str
    chapter_id: Optional[str] = None
    arc_id: Optional[str] = None
    volume_id: Optional[str] = None
    act_id: Optional[str] = None
    scene_id: Optional[str] = None
    constraints: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievedContext:
    canon: List[Dict[str, Any]] = field(default_factory=list)
    characters: List[Dict[str, Any]] = field(default_factory=list)
    timeline: List[Dict[str, Any]] = field(default_factory=list)
    chapters: List[Dict[str, Any]] = field(default_factory=list)
    scenes: List[Dict[str, Any]] = field(default_factory=list)
    style: List[Dict[str, Any]] = field(default_factory=list)
    research: List[Dict[str, Any]] = field(default_factory=list)
    unresolved_threads: List[Dict[str, Any]] = field(default_factory=list)
    series_outline: List[Dict[str, Any]] = field(default_factory=list)
    volume_outlines: List[Dict[str, Any]] = field(default_factory=list)
    act_outlines: List[Dict[str, Any]] = field(default_factory=list)
    recent_chapter_summaries: List[Dict[str, Any]] = field(default_factory=list)
    character_snapshots: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AgentOutput:
    content: str
    memory_updates: List[Dict[str, Any]] = field(default_factory=list)
    continuity_risks: List[str] = field(default_factory=list)
    eval_scores: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
