"""Fifteen-puzzle solver via A* search with Manhattan distance, built from scratch."""

from .puzzle import goal_state, is_solvable, manhattan_distance, solve

__version__ = "0.1.0"

__all__ = ["goal_state", "manhattan_distance", "is_solvable", "solve"]
