import re

import pytest

from conftest import assert_bash_exec, assert_complete


@pytest.mark.bashcomp(ignore_env=r"^-declare -f _comp_cmd_tar$")
class TestTar:
    @pytest.fixture(scope="class")
    def gnu_tar(self, bash):
        got = assert_bash_exec(bash, "tar --version || :", want_output=True)
        if not re.search(r"\bGNU ", got):
            pytest.skip("Not GNU tar")

    @pytest.mark.complete("tar ", shopt=dict(failglob=True))
    def test_1(self, bash, completion):
        assert completion

    # Test "f" when mode is not as first option
    @pytest.mark.complete("tar zfc ", cwd="tar")
    def test_2(self, completion):
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar cf ", cwd="tar")
    def test_3(self, completion):
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar tf archive.tar.xz dir/file", cwd="tar")
    def test_4(self, completion):
        assert completion == "dir/fileA dir/fileB dir/fileC".split()

    @pytest.mark.complete("tar cTfvv NOT_EXISTS DONT_CREATE.tar ", cwd="tar")
    def test_5(self, completion):
        assert completion == "archive.tar.xz dir/ dir2/ escape.tar".split()

    @pytest.mark.complete("tar xvf ", cwd="tar")
    def test_6(self, completion):
        assert completion == "archive.tar.xz dir/ dir2/ escape.tar".split()

    @pytest.mark.complete("tar -c")
    def test_7(self, completion, gnu_tar):
        """Test short options."""
        assert completion

    @pytest.mark.complete("tar -zcf ", cwd="tar")
    def test_8(self, completion, gnu_tar):
        """Test mode not as first option."""
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar -cf ", cwd="tar")
    def test_9(self, completion, gnu_tar):
        """Test that we don't suggest rewriting existing archive."""
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar -c --file ", cwd="tar")
    def test_10(self, completion, gnu_tar):
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar -cvv --file ", cwd="tar")
    def test_11(self, completion, gnu_tar):
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete("tar -tf archive.tar.xz dir/file", cwd="tar")
    def test_12(self, completion, gnu_tar):
        """Test archive listing."""
        assert completion == "dir/fileA dir/fileB dir/fileC".split()

    @pytest.mark.complete("tar -t --file archive.tar.xz dir/file", cwd="tar")
    def test_13(self, completion, gnu_tar):
        """Test archive listing with --file."""
        assert completion == "dir/fileA dir/fileB dir/fileC".split()

    @pytest.mark.complete("tar --block")
    def test_14(self, completion, gnu_tar):
        assert completion == "--block-number --blocking-factor=".split()

    @pytest.mark.complete("tar --add-fil")
    def test_15(self, completion, gnu_tar):
        assert completion == "e="
        assert not completion.endswith(" ")

    @pytest.mark.complete("tar -cf /dev/null --posi")
    def test_16(self, completion, gnu_tar):
        assert completion == "x"
        assert completion.endswith(" ")

    @pytest.mark.complete("tar --owner=")
    def test_17(self, bash, completion, gnu_tar, output_sort_uniq):
        users = output_sort_uniq("compgen -u")
        assert completion == users

    @pytest.mark.complete("tar --group=")
    def test_18(self, bash, completion, gnu_tar, output_sort_uniq):
        groups = output_sort_uniq("compgen -g")
        assert completion == groups

    # Use -b for this as -b is still not handled by tar's completion
    @pytest.mark.complete("tar -cvvfb ")
    def test_19(self, bash, completion, gnu_tar):
        """Test short option -XXXb <TAB> (arg required)."""
        assert not completion

    # Use bsdtar here as it completes to only 'zc zt zx'
    # -- 'tar' can be GNU tar and have more options
    @pytest.mark.complete("bsdtar z")
    def test_20(self, bash, completion):
        assert completion == "zc zt zx".split()

    @pytest.mark.complete("bsdtar cbfvv NON_EXISTENT ", cwd="tar")
    def test_21(self, bash, completion):
        """Test _second_ option in "old" argument."""
        assert completion == "dir/ dir2/".split()

    @pytest.mark.complete(r"tar tf escape.tar a/b\'", cwd="tar")
    def test_22(self, bash, completion):
        """Test listing escaped chars in old option."""
        assert completion == "c/"

    # Test long options (gnu style)
    @pytest.mark.complete("tar --create --file created.tar ", cwd="tar")
    def test_23(self, completion):
        assert completion == "archive.tar.xz dir/ dir2/ escape.tar".split()

    # Test detection of file type by extension, J is for .xz
    @pytest.mark.complete("tar xJf ", cwd="tar")
    def test_24(self, completion):
        assert completion == "archive.tar.xz dir/ dir2/".split()

    # Test compression detection of gnu style options
    @pytest.mark.complete("tar --extract --xz --file ", cwd="tar")
    def test_25(self, completion):
        assert completion == "archive.tar.xz dir/ dir2/".split()

    # TODO: "tar tf escape.tar a/b"


@pytest.mark.bashcomp(cmd="bsdtar")
class TestBsdtarShortOptions:
    @pytest.mark.complete("bsdtar ")
    def test_no_options(self, completion):
        assert completion == ["c", "t", "x"]

    @pytest.mark.parametrize(
        "args",
        [
            "-tf",
            "t -vf",
            "--list -vf",
            "-C . -tvf",
            "-C -c -tf",
            "-C-c -tf",
            "tC -c -vf",
            "tC . -vf",
            "-t -z -f",
            "-t - -f",
            '"-tf"',
            '-t "-v" -f',
            '-t "--exclude=*.tmp" -f',
            '-t -C"${dir:-.}" -f',
            "-t --exclude -c -f",
            "-t --exclude -c -vf",
            "-t -W exclude -c -f",
            "-tWexclude -c -vf",
        ],
    )
    def test_archive(self, bash, args):
        assert assert_complete(bash, f"bsdtar {args} ", cwd="bsdtar") == [
            "test.pax",
            "test.rar",
        ]

    @pytest.mark.parametrize(
        "args",
        [
            "-cb",
            "-tCf",
            "-tbf",
            "-tfarchivef",
            "-t -C -tf",
            "-t -f -tf",
            "-t -- -tf",
            "-t -- -f",
            "-t --exclude -tf",
            "-t -W exclude -tf",
        ],
    )
    def test_no_archive(self, bash, args):
        assert not assert_complete(bash, f"bsdtar {args} ", cwd="bsdtar")

    @pytest.mark.parametrize("args", ["-t $flags -f", "$flags -t -f"])
    def test_variable(self, bash, args):
        assert assert_complete(
            bash, f"bsdtar {args} ", env={"flags": "-v"}, cwd="bsdtar"
        ) == ["test.pax", "test.rar"]

    @pytest.mark.complete("bsdtar -cf ", cwd="tar")
    def test_create(self, completion):
        assert completion == ["dir/", "dir2/"]

    @pytest.mark.parametrize(
        "args,trail",
        [("-tJf", ""), ("-t -Jvf", ""), ('-t "-Jvf"', ""), ("-tf", " --xz")],
    )
    def test_xz(self, bash, args, trail):
        assert assert_complete(
            bash, f"bsdtar {args} ", trail=trail, cwd="tar"
        ) == ["archive.tar.xz", "dir/", "dir2/"]

    @pytest.mark.complete("bsdtar -vf test.", trail=" -C -c -t", cwd="bsdtar")
    def test_mode_after_cursor(self, completion):
        assert completion == ["test.pax", "test.rar"]


@pytest.mark.bashcomp(
    ignore_env=r"^-declare -f _comp_cmd_tar$",
    pre_cmds=["tar() { printf 'bsdtar 3.8.9\\n'; }"],
)
class TestTarWithBsdtarVersion:
    @pytest.mark.complete("tar -tf ", cwd="tar")
    def test_archive_argument(self, completion):
        assert completion == ["archive.tar.xz", "dir/", "dir2/", "escape.tar"]


@pytest.mark.bashcomp(
    ignore_env=r"^-declare -f _comp_cmd_tar$",
    pre_cmds=["tar() { return 1; }"],
)
class TestTarWithoutVersion:
    @pytest.mark.complete("tar -tf ", cwd="tar")
    def test_archive_argument(self, completion):
        assert not completion
