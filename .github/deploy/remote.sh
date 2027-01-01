#!/usr/bin/env bash
# Keep the original theme until the runner confirms the public pages work.
set -euo pipefail
trap 'echo "Server check failed at remote.sh line $LINENO (status $?)" >&2' ERR
[[ $PWD =~ ^/tmp/ht-[[:alnum:]]{10}$ && -O . && ! -e previous ]]
dest=$1
if [[ $dest == "~/"* ]]; then dest=$HOME/${dest:2}; fi
if [[ $dest != /* ]]; then dest=$OLDPWD/$dest; fi
[[ -d $dest && ! -L ${dest%/} ]]
THEME_PATH=$(realpath "$dest")
export THEME_PATH
[[ $THEME_PATH == */wp-content/themes/haunted-tech-wptheme-main ]]
[[ -f $THEME_PATH/style.css && -f $THEME_PATH/functions.php ]]
echo 'Validated destination and private staging directory'
# Use a writable file for exclusive locking on network-mounted directories.
umask 077
exec 9>>"$HOME/.haunted-tech-deployment.lock"
flock -n 9 || { echo 'Could not acquire deployment lock' >&2; exit 1; }
umask 022
for php in php8.4 php8.3 php8.2 php8.1 php8.0 php8.5 php; do
    if command -v "$php" >/dev/null && "$php" -r 'exit(PHP_VERSION_ID >= 80000 ? 0 : 1);'; then
        break
    fi
done
"$php" -r 'exit(PHP_VERSION_ID >= 80000 ? 0 : 1);'
echo "Checking WordPress with $php"
site() {
    local output
    output=$("$php" site.php "$1" </dev/null) || { echo "WordPress $1 failed" >&2; return 1; }
    printf '%s\n' "$output"
    grep -Fxq 'Verified codalanguez.com and active Haunted Tech theme' <<< "$output"
}
site verify
grep -Eq '^Theme Name:[[:space:]]+Haunted Tech[[:space:]]*$' new/style.css
for file in functions.php theme.json assets/main.js mu-plugins/coda-mcp-worker-guard.php scripts/{install,check}-mcp-worker-guard.php; do
    test -s "new/$file"
done
test -z "$(find new "$THEME_PATH" -type l -print -quit)"
find new -name '*.php' -print0 | xargs -0 -n1 "$php" -l >/dev/null
# Preserve server-local exclusions used by the original workflow.
filters=(--exclude=.git/ --exclude=.github/ --exclude=node_modules/
         --exclude=.DS_Store --exclude='*.log' --exclude=.env --exclude='.env.*')
verify_copy() {
    local delta
    delta=$(rsync -rcni --delete "${filters[@]}" "$1/" "$THEME_PATH/") || return 1
    [[ -z $delta ]]
}
mkdir previous
rsync -a "${filters[@]}" "$THEME_PATH/" previous/
verify_copy previous
echo 'Verified previous theme snapshot'
restore() {
    trap - EXIT ERR
    trap '' HUP INT TERM PIPE
    echo 'Deployment unconfirmed. Restoring previous theme.' >&2 || true
    if ! rsync -ac --delete-delay --delay-updates "${filters[@]}" previous/ "$THEME_PATH/" ||
       ! verify_copy previous; then
        echo "CRITICAL: restore failed. Snapshot retained in $PWD/previous" >&2
        exit 2
    fi
    echo 'Previous theme restored and verified' >&2 || true
    site refresh || { echo 'Restored files but cache refresh failed' >&2; exit 2; }
    exit 1
}
trap restore EXIT
trap 'exit 1' HUP INT TERM
# Install the guard before the release. Never mirror the shared MU directory.
rsync -acR --chmod=D755,F644 new/./mu-plugins/coda-mcp-worker-guard.php \
    new/./scripts/install-mcp-worker-guard.php "$THEME_PATH/"
"$php" "$THEME_PATH/scripts/install-mcp-worker-guard.php" </dev/null
rsync -ac --delete-delay --delay-updates --chmod=D755,F644 "${filters[@]}" new/ "$THEME_PATH/"
verify_copy new
"$php" "$THEME_PATH/scripts/refresh-links-signup-cache.php" </dev/null
site refresh
guard=$("$php" "$THEME_PATH/scripts/check-mcp-worker-guard.php" </dev/null)
printf '%s\n' "$guard"
grep -Fxq 'MCP POST initialize status: 200' <<< "$guard"
# EOF, a negative result or a missing response all leave the recovery trap armed.
echo 'HT_AWAITING_SMOKE'
IFS= read -rt 240 verdict
[[ $verdict == accept ]]
trap - EXIT HUP INT TERM
echo 'HT_RELEASE_ACCEPTED'
