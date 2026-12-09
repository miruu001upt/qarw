"""Pydantic request/response models for the simulation API."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.simulation import DEFAULT_SHOTS


class SimulateRequest(BaseModel):
    """A live simulation request: a supported experiment id + allowed params."""

    experimentId: str
    params: dict[str, float] = Field(default_factory=dict)
    shots: int = DEFAULT_SHOTS


class SimulateResponse(BaseModel):
    experimentId: str
    params: dict[str, float]
    shots: int
    counts: dict[str, int]
    idealP1: float
    simulator: str


class ErrorResponse(BaseModel):
    error: str
