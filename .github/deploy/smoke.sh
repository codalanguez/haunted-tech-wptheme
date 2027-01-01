#!/usr/bin/env bash
set -euo pipefail
page=$(mktemp)
trap 'rm -f -- "$page"' EXIT
fetch() {
    curl --fail --silent --show-error --retry 2 --retry-all-errors --retry-delay 4 \
         --max-time 15 --max-filesize 8388608 --user-agent 'Haunted-Tech-Deploy-Check/1.0' \
         --output "$page" "$@"
}
expect() {
    grep -Fq "$1" "$page" || { echo "Missing page marker: $1" >&2; exit 1; }
}
if [[ ${1:-} == product ]]; then
    # This external dependency cannot be repaired by reverting Haunted Tech.
    result=$(fetch --location --max-redirs 3 --write-out '%{http_code} %{url_effective}' \
        'https://codalanguez.com/mechape/')
    [[ $result == '200 https://codemonkeyarts.com/mechape/' ]]
    grep -Eq 'Desktop [0-9]+(\.[0-9]+){2}[^<]+Obsidian [0-9]+(\.[0-9]+){2}' "$page"
    expect 'Cloud API charges are separate.'
    expect 'https://payhip.com/b/OAadS'
    echo 'PASS MechApe redirect and product page'
    exit
fi
query="?deploy-check=${GITHUB_SHA:?}-${GITHUB_RUN_ID:?}-${GITHUB_RUN_ATTEMPT:?}"
[[ $(fetch --write-out '%{http_code}' "https://codalanguez.com/the-first-sky/$query") == 200 ]]
expect 'class="flagship-serial"'
expect 'data-serial-action="start-reading"'
expect 'data-serial-action="episode-read"'
expect 'data-serial-action="follow-substack"'
expect 'data-serial="custodian"'
expect 'href="https://codalanguez.com/start-here/"'
echo 'PASS reader funnel'
[[ $(fetch --write-out '%{http_code}' "https://codalanguez.com/$query") == 200 ]]
expect 'id="hero-slider"'
expect 'aria-label="Story carousel"'
expect 'data-serial-action="start-reading"'
expect 'https://codemonkeyarts.com/mechape-author-suite/'
echo 'PASS homepage carousel and Author Suite'
for path in lab mechape; do
    target=https://codemonkeyarts.com/
    if [[ $path == mechape ]]; then target+=mechape/; fi
    result=$(fetch --write-out '%{http_code} %{redirect_url}' "https://codalanguez.com/$path/")
    [[ $result == "301 $target" || $result == "308 $target" ]]
    echo "PASS /$path/ redirect"
done
