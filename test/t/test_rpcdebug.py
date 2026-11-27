import pytest


class TestRpcdebug:
    @pytest.mark.complete("rpcdebug -")
    def test_1(self, completion):
        assert completion

    @pytest.mark.complete("rpcdebug -s ")
    def test_set_without_module(self, completion):
        assert not completion

    @pytest.mark.complete("rpcdebug -c ")
    def test_clear_without_module(self, completion):
        assert not completion
