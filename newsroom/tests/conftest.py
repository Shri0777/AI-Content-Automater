"""Fixtures shared by the newsroom tests."""

import pytest
from django.contrib.auth import get_user_model

from newsroom.tests.selection import empty_source_list
from planning.models import ContentPlan


@pytest.fixture
def plan(db):
    """A saved plan belonging to a new user."""
    user = get_user_model().objects.create_user(
        email="ada@example.com", password="correct-horse-battery-staple"
    )
    return ContentPlan.objects.create(user=user, name="Tech news")


@pytest.fixture
def no_sources(monkeypatch):
    """Read no sources, so a test sees only the articles it stores itself."""
    monkeypatch.setattr("newsroom.ingest.get_sources", empty_source_list)
