#!/bin/sh
# Builds filmneg.app: a Mac app you start like any other (Dock, Launchpad,
# Spotlight). Opening it asks for a folder of scans; dropping a folder or a
# TIFF on its icon opens that one. It starts filmneg in the background and
# your browser opens at http://127.0.0.1:8765. Starting it again (another
# folder) stops the filmneg that was running first.
#
#   ./make-mac-app.sh              # puts filmneg.app on the Desktop
#   ./make-mac-app.sh /Applications
#
# Run it once from the filmneg folder after `pip install -e .`. The app keeps
# using this folder's code, so `git pull` updates the app too.
set -e
here="$(cd "$(dirname "$0")" && pwd)"
dest="${1:-$HOME/Desktop}"
bin="$here/.venv/bin/filmneg"
if [ ! -x "$bin" ]; then
  bin="$(command -v filmneg || true)"
fi
if [ -z "$bin" ] || [ ! -x "$bin" ]; then
  echo "filmneg isn't installed yet. In $here run:"
  echo "  python3 -m venv .venv && source .venv/bin/activate && pip install -e ."
  exit 1
fi

script="$(mktemp "${TMPDIR:-/tmp}/filmneg.XXXXXX")"
cat > "$script" <<EOF
property filmneg : "$bin"

on run
	set startAt to path to home folder
	try
		set startAt to POSIX file (do shell script "cat ~/.filmneg-last-folder") as alias
	end try
	set f to choose folder with prompt "Choose a folder of scans (or a roll)" default location startAt
	startFilmneg(POSIX path of f)
end run

on open theItems
	startFilmneg(POSIX path of (item 1 of theItems))
end open

on startFilmneg(p)
	-- remember the folder for next time; stop a filmneg that is still running
	set cmd to "p=" & quoted form of p & "; d=\"\$p\"; [ -d \"\$d\" ] || d=\$(dirname \"\$d\"); printf %s \"\$d\" > ~/.filmneg-last-folder; "
	set cmd to cmd & "lsof -ti tcp:8765 | xargs kill 2>/dev/null; sleep 0.5; "
	set cmd to cmd & quoted form of filmneg & " \"\$p\" > /tmp/filmneg.log 2>&1 & pid=\$!; "
	-- big scans take a few seconds to load before the browser opens
	set cmd to cmd & "for i in \$(seq 120); do lsof -ti tcp:8765 >/dev/null && { echo ok; exit 0; }; kill -0 \$pid 2>/dev/null || break; sleep 0.5; done; tail -n 5 /tmp/filmneg.log"
	set r to do shell script cmd
	if r is not "ok" then display dialog "filmneg didn't start:" & return & return & r buttons {"OK"} default button 1 with icon caution
end startFilmneg
EOF

app="$dest/filmneg.app"
rm -rf "$app"
osacompile -o "$app" "$script"
rm -f "$script"
echo "Made $app"
echo "Drag it to the Dock to keep it there."
