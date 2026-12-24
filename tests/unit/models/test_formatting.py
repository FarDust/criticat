"""Tests for the structured review feedback models."""

from criticat.models.formatting import IssueBoundingBox


def test_bounding_box_accepts_fractional_coordinates() -> None:
    location = IssueBoundingBox.model_validate({"bounding_box": [50, 120.5, 550, 180]})
    assert location.bounding_box == [50, 120.5, 550, 180]
