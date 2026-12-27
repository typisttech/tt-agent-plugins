set -eu
case "$1" in
stock-boundary)
  go test ./...
  shared=$(go list ./internal/stock/internal/...)
  test -n "$shared"
  for a in csv feed; do go list -deps ./internal/stock/$a | grep -Fx "$shared"; done
  printf 'package shipping\nimport _ "%s"\n' "$shared" >internal/shipping/probe.go
  if go build ./internal/shipping 2> /tmp/probe-error; then exit 1; fi
  grep 'use of internal package .* not allowed' /tmp/probe-error
  ;;
label-refactor)
  go test -v ./...
  go doc -all ./labels
  ;;
group-*)
  cp "/checks/$1.go" ./focus_probe_test.go
  go test -race -count=5 -timeout=30s ./...
  ;;
esac
