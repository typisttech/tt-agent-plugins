#!/bin/sh
set -eu

module_path=$(git rev-parse --show-prefix)
git_dir=$(git rev-parse --absolute-git-dir)
tree=$(git write-tree)

scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
trap 'exit 1' HUP INT TERM

mkdir "$scratch/tree"
(
    cd "$scratch/tree"
    snapshot=$PWD
    index="$snapshot/../index"

    # Read a single staged tree into a separate index and working tree.
    GIT_INDEX_FILE="$index" git --git-dir="$git_dir" --work-tree=. read-tree --no-sparse-checkout "$tree"
    GIT_INDEX_FILE="$index" git --git-dir="$git_dir" --work-tree=. checkout-index --all

    module_dir="$snapshot/${module_path%/}"
    if [ ! -f "$module_dir/go.mod" ]; then
        printf 'No staged go.mod in %s. Run from a Go module root.\n' "${module_path:-.}" >&2
        exit 1
    fi
    cd "$module_dir"

    # Keep workspace discovery inside the staged checkout.
    workspace=off
    workspace_dir=$PWD
    while :; do
        if [ -f "$workspace_dir/go.work" ]; then
            workspace="$workspace_dir/go.work"
            break
        fi
        [ "$workspace_dir" != "$snapshot" ] || break
        workspace_dir=${workspace_dir%/*}
    done

    GOWORK="$workspace" go test -count=1 ./...
)
