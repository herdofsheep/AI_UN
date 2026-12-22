import pytest

from aiun import setup


@pytest.fixture(autouse=True, scope="session")
def no_tools():
    """The tests do not need the versions of git and of the model tools."""
    setup._output = lambda *command: "test"
