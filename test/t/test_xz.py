import pytest

from conftest import assert_complete


class TestXz:
    @pytest.mark.complete("xz ")
    def test_1(self, completion):
        assert completion

    @pytest.mark.complete("xz -d xz/")
    def test_2(self, completion):
        assert (
            completion
            == "a/ bashcomp.lzma bashcomp.tar.xz bashcomp.tlz "
            "bashcomp.xz".split()
        )

    @pytest.mark.complete("xz xz/")
    def test_3(self, completion):
        assert completion == "a/ bashcomp.tar".split()

    @pytest.mark.complete("xz ~")
    def test_4(self, completion):
        assert completion

    @pytest.mark.complete("xz -", require_cmd=True)
    def test_5(self, completion):
        assert completion

    @pytest.mark.parametrize("opt", ["--delta", "--lzma1", "--lzma2"])
    @pytest.mark.parametrize("with_equal", [False, True])
    def test_optional_filter_arg(self, bash, opt, with_equal):
        """optional arg only with "=", else next word is a file"""
        if with_equal:
            completion = assert_complete(bash, "xz %s=" % opt)
            assert not completion
        else:
            completion = assert_complete(bash, "xz %s xz/" % opt)
            assert completion == "a/ bashcomp.tar".split()
