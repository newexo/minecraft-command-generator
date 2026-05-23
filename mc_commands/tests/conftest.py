"""Shared fixtures for mc_commands tests."""

import pytest
from minecraft_data.data import SUPPORTED_VERSIONS


@pytest.fixture(params=SUPPORTED_VERSIONS)
def version(request):
    """A supported Minecraft version. Tests using this fixture run once per version."""
    return request.param
