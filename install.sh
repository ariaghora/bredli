#!/bin/sh
# Build canopy from this repository and install it. Run `sh install.sh --help` for the options.
# The repository is never written to: the build happens in a temporary directory that is removed on exit.
set -eu

ROOT=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
PREFIX=${PREFIX:-/usr/local}
ACTION=install
TMP=''
STAGED=''
SUDO=''

say() { printf '%s\n' "$*"; }
warn() { printf 'warning: %s\n' "$*" >&2; }
die() { printf 'install.sh: error: %s\n' "$*" >&2; exit 1; }

usage() {
	cat <<'EOF'
Usage: sh install.sh [--prefix DIR] [--uninstall] [--help]

Builds canopy from this repository and installs it to $PREFIX/bin/canopy.

  --prefix DIR   install under DIR instead of /usr/local (the PREFIX environment variable does the same)
  --uninstall    remove $PREFIX/bin/canopy
  --help         show this text

sudo is used, after a notice, only when the destination directory is not writable.
Run it again after any change to runtime/: the installed binary embeds a snapshot of that folder.
EOF
}

cleanup() {
	if [ -n "$STAGED" ]; then $SUDO rm -f "$STAGED"; fi
	if [ -n "$TMP" ]; then rm -rf "$TMP"; fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

while [ $# -gt 0 ]; do
	case $1 in
	--prefix)
		[ $# -ge 2 ] || die '--prefix needs a directory'
		PREFIX=$2
		shift 2
		;;
	--prefix=*)
		PREFIX=${1#--prefix=}
		shift
		;;
	--uninstall)
		ACTION=uninstall
		shift
		;;
	-h | --help)
		usage
		exit 0
		;;
	*) die "unknown option: $1 (see --help)" ;;
	esac
done

[ -n "$PREFIX" ] || die 'the prefix is empty'
case $PREFIX in
/*) ;;
*) PREFIX=$PWD/$PREFIX ;;
esac
BIN=$PREFIX/bin
DEST=$BIN/canopy

# Sets SUDO to sudo only when the nearest existing parent of the bin directory is not writable.
choose_sudo() {
	nearest=$BIN
	while [ ! -d "$nearest" ]; do nearest=$(dirname -- "$nearest"); done
	if [ -w "$nearest" ]; then
		SUDO=''
	else
		command -v sudo >/dev/null 2>&1 || die "$nearest is not writable and sudo is not available (try --prefix DIR)"
		say "$nearest is not writable: using sudo, which may ask for your password."
		SUDO=sudo
	fi
}

if [ "$ACTION" = uninstall ]; then
	if [ ! -e "$DEST" ] && [ ! -L "$DEST" ]; then
		say "Nothing to uninstall: $DEST does not exist."
		exit 0
	fi
	choose_sudo
	$SUDO rm -f "$DEST" || die "could not remove $DEST"
	say "Removed $DEST"
	exit 0
fi

command -v odin >/dev/null 2>&1 || die 'odin was not found on PATH. Install the Odin compiler (macOS: brew install odin) and run this again.'
command -v cc >/dev/null 2>&1 || die 'cc was not found on PATH. canopy needs a C compiler (macOS: xcode-select --install) and run this again.'
[ -f "$ROOT/src/main.odin" ] || die "$ROOT does not look like the canopy repository (src/main.odin is missing)"
say "Odin: $(odin version)"

TMP=$(mktemp -d "${TMPDIR:-/tmp}/canopy-install.XXXXXX") || die 'could not create a temporary directory'

say 'Building canopy ...'
(cd "$TMP" && odin build "$ROOT/src" -out:"$TMP/canopy" -o:speed -vet -strict-style) || die 'odin build failed'
[ -x "$TMP/canopy" ] || die 'odin build did not produce a canopy executable'

choose_sudo
say "Installing $DEST ..."
$SUDO mkdir -p "$BIN" || die "could not create $BIN"
STAGED=$BIN/.canopy.install.$$
$SUDO cp "$TMP/canopy" "$STAGED" || die "could not copy canopy into $BIN"
$SUDO chmod 755 "$STAGED" || die "could not set the mode of $STAGED"
$SUDO mv -f "$STAGED" "$DEST" || die "could not move canopy to $DEST"
STAGED=''

# Verify with the installed binary alone: a fresh directory, CANOPY_RUNTIME unset, output compared with python3.
V=$TMP/verify
mkdir "$V"
cat >"$V/prog.py" <<'EOF'
nums: list[int] = [3, 1, 2]
nums.append(5)
nums[0] += 10
d: dict[str, int] = {"a": 1, "b": 2}
d["c"] = len(nums)
total: int = 0
for n in nums:
    total += n
print(nums, total)
print(d, len(d), "b" in d)
EOF
say 'Verifying the installed binary ...'
(
	ulimit -t 120 2>/dev/null || true
	ulimit -f 4096 2>/dev/null || true
	cd "$V"
	env -u CANOPY_RUNTIME "$DEST" prog.py -o prog.bin >build.txt 2>&1 || {
		cat build.txt >&2
		exit 1
	}
	./prog.bin >got.txt 2>&1
) || die "the installed canopy failed to compile or run a test program (it is installed at $DEST)"
if command -v python3 >/dev/null 2>&1; then
	(cd "$V" && ulimit -t 60 2>/dev/null; python3 -I -B prog.py >exp.txt 2>&1) || die 'python3 could not run the test program'
	cmp -s "$V/got.txt" "$V/exp.txt" || die "the installed canopy printed different output than python3 (it is installed at $DEST)"
	say 'OK: the installed canopy compiled a program and its output matches python3.'
else
	warn 'python3 not found: the test program ran, but its output was not compared.'
fi
say "Installed: $DEST"

if [ -n "${CANOPY_RUNTIME:-}" ]; then
	warn "CANOPY_RUNTIME is set to '$CANOPY_RUNTIME' in your environment, so canopy compiles that runtime folder instead of its embedded copy. Run 'unset CANOPY_RUNTIME' to use the embedded one."
fi
found=$(command -v canopy 2>/dev/null || true)
if [ -z "$found" ]; then
	warn "$BIN is not on your PATH, so 'canopy' alone will not be found. Add it, or run $DEST directly."
elif [ ! "$found" -ef "$DEST" ]; then
	warn "a different canopy comes first on your PATH: $found (just installed: $DEST)"
fi
