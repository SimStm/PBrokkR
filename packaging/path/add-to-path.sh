#!/bin/sh
# Makes `pbrokkr-cli` (and `pbrokkr`) work in any new terminal on macOS and Linux, for the current user only.
#
#   sh add-to-path.sh            add
#   sh add-to-path.sh --remove   remove again
#
# It writes two small launchers into ~/.local/bin that run the programs in this folder, and, when ~/.local/bin is
# not on your PATH yet, adds one line to your shell's startup file (~/.zshrc, ~/.bashrc or ~/.profile).
# Moved the folder? Run this script again from the new place.
set -eu

here="$(cd "$(dirname "$0")" && pwd -P)"
bin="${PBROKKR_BIN_DIR:-$HOME/.local/bin}"
marker="# added by PBrokkR add-to-path.sh"

case "${SHELL:-}" in
  */zsh) rc="$HOME/.zshrc" ;;
  */bash) if [ "$(uname)" = "Darwin" ]; then rc="$HOME/.bash_profile"; else rc="$HOME/.bashrc"; fi ;;
  *) rc="$HOME/.profile" ;;
esac
rc="${PBROKKR_RC_FILE:-$rc}"

if [ "${1:-}" = "--remove" ]; then
  for name in pbrokkr-cli pbrokkr; do
    if [ -f "$bin/$name" ] && grep -q "PBrokkR launcher" "$bin/$name"; then rm -f "$bin/$name"; echo "Removed $bin/$name"; fi
  done
  if [ -f "$rc" ] && grep -q "$marker" "$rc"; then
    grep -v "$marker" "$rc" > "$rc.pbrokkr-tmp" && mv "$rc.pbrokkr-tmp" "$rc"
    echo "Removed the PATH line from $rc"
  fi
  exit 0
fi

if [ ! -x "$here/pbrokkr-cli" ]; then
  echo "pbrokkr-cli is not next to this script: run it from the PBrokkR folder." >&2
  exit 1
fi

mkdir -p "$bin"
for name in pbrokkr-cli pbrokkr; do
  [ -x "$here/$name" ] || continue
  printf '#!/bin/sh\n# PBrokkR launcher (sh add-to-path.sh --remove deletes it)\nexec "%s/%s" "$@"\n' "$here" "$name" > "$bin/$name"
  chmod +x "$bin/$name"
  echo "Wrote $bin/$name"
done

case ":$PATH:" in
  *":$bin:"*) ;;
  *)
    if ! { [ -f "$rc" ] && grep -q "$marker" "$rc"; }; then
      printf '\nexport PATH="%s:$PATH" %s\n' "$bin" "$marker" >> "$rc"
      echo "Added $bin to your PATH in $rc"
    fi ;;
esac

echo "Done. Open a NEW terminal and try:  pbrokkr-cli --version"
