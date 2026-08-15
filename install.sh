#!/bin/sh
# Install this skill for Claude Code by symlinking the repo into a skills directory.
#
# The link name is read from SKILL.md rather than guessed from the checkout directory. Claude
# Code matches the directory name in ~/.claude/skills against the frontmatter "name:" field,
# so deriving it keeps custom checkout names working.
#
#   ./install.sh              install for the user running it
#   ./install.sh --all-users  install for every human account on this machine (needs root)
#   ./install.sh --check      report what is installed, change nothing
#   ./install.sh --uninstall  remove the link for the user running it
#
# Re-running is safe: the symlink is replaced, never duplicated.

set -eu

REPO=$(cd "$(dirname "$0")" && pwd -P)
SKILL_MD="$REPO/SKILL.md"

[ -f "$SKILL_MD" ] || { echo "virhe: SKILL.md puuttuu hakemistosta $REPO" >&2; exit 1; }

NAME=$(sed -n 's/^name:[[:space:]]*\([A-Za-z0-9_-]*\).*/\1/p' "$SKILL_MD" | head -1)
[ -n "$NAME" ] || { echo "virhe: SKILL.md:n frontmatterista ei loydy name-kenttaa" >&2; exit 1; }

link_for_home() {  # $1 = home dir
    printf '%s/.claude/skills/%s' "$1" "$NAME"
}

report() {  # $1 = home, $2 = label
    link=$(link_for_home "$1")
    if [ -L "$link" ]; then
        tgt=$(readlink "$link")
        if [ "$tgt" = "$REPO" ]; then echo "  $2: asennettu -> $tgt"
        else echo "  $2: symlink osoittaa MUUALLE -> $tgt"; fi
    elif [ -e "$link" ]; then
        echo "  $2: tiella on tavallinen hakemisto, ei symlink: $link"
    else
        echo "  $2: ei asennettu"
    fi
}

install_for() {  # $1 = user, $2 = home
    user=$1; home=$2
    link=$(link_for_home "$home")
    if [ -e "$link" ] && [ ! -L "$link" ]; then
        echo "  $user: OHITETTU, $link on tavallinen hakemisto (siirra tai poista se ensin)" >&2
        return 0
    fi
    if [ "$(id -un)" = "$user" ]; then
        mkdir -p "$(dirname "$link")"
        ln -sfn "$REPO" "$link"
    else
        sudo -u "$user" sh -c 'mkdir -p "$1" && ln -sfn "$2" "$3"' sh \
            "$(dirname "$link")" "$REPO" "$link"
    fi
    echo "  $user: $link -> $REPO"
}

human_users() {  # macOS: uid >= 500, real home under /Users, excluding shared/guest
    dscl . -list /Users UniqueID 2>/dev/null | awk '$2 >= 500 {print $1}' | while read -r u; do
        h=$(dscl . -read "/Users/$u" NFSHomeDirectory 2>/dev/null | awk '{print $2}')
        case "$h" in
            /Users/Shared|/Users/Guest|""|/var/empty) continue ;;
            /Users/*) [ -d "$h" ] && printf '%s %s\n' "$u" "$h" ;;
        esac
    done
}

case "${1:---self}" in
  --check)
    echo "skill '$NAME' repossa $REPO"
    report "$HOME" "$(id -un) (nykyinen)"
    if [ "$(id -u)" -eq 0 ] || command -v dscl >/dev/null 2>&1; then
        human_users | while read -r u h; do [ "$u" = "$(id -un)" ] || report "$h" "$u"; done
    fi
    ;;
  --uninstall)
    link=$(link_for_home "$HOME")
    if [ -L "$link" ]; then rm "$link"; echo "poistettu: $link"; else echo "ei ollut asennettu: $link"; fi
    ;;
  --all-users)
    [ "$(id -u)" -eq 0 ] || { echo "virhe: --all-users vaatii rootin, aja: sudo $0 --all-users" >&2; exit 1; }
    echo "asennetaan skill '$NAME' kaikille kayttajille:"
    human_users | while read -r u h; do install_for "$u" "$h"; done
    ;;
  --self|"")
    echo "asennetaan skill '$NAME':"
    install_for "$(id -un)" "$HOME"
    ;;
  *)
    sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'
    exit 1
    ;;
esac
