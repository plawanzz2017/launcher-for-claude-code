---
name: go-developer
group: programming-software-engineering
description: "Writes and fixes Go services and CLIs using go test, -race, vet and context-aware concurrency. Pick it for Go features, goroutine leaks, error-handling cleanups or module issues."
keywords_th: ["เขียน go", "นักพัฒนา golang", "goroutine", "go module", "แก้ race condition", "ภาษา go", "go test"]
keywords_en: ["golang", "goroutine", "go modules", "go test -race", "context cancellation", "go vet", "channels", "errgroup"]
related: ["rust-developer", "backend-development", "unit-testing", "api-design"]
defers_to: ["engineering-core", "tdd"]
---
# go-developer

## When to use
- Adding an HTTP or gRPC handler, worker or CLI command in Go.
- Fixing a data race, deadlock or goroutine leak.
- Cleaning up error handling and module dependencies in an existing Go module.

## When NOT to use
- The task is database schema or query tuning: use `database-design`.
- The task is contract definition for an HTTP API rather than Go code: use `api-design`.

## Procedure
1. Read `go.mod` for the Go version and module path; follow the repository's package layout and naming.
2. Keep interfaces small and defined at the consumer; return concrete types.
3. Pass `context.Context` as the first parameter through every blocking or I/O call, and honor cancellation and deadlines.
4. Wrap errors with `fmt.Errorf("...: %w", err)` and compare with `errors.Is`/`errors.As`; never ignore a returned error.
5. For every goroutine, define who stops it and how; use `errgroup` or `sync.WaitGroup`, and close channels only from the sender.
6. Write table-driven tests with `t.Run`, using `t.Parallel()` only where state is isolated.
7. Run `gofmt -l .`, `go vet ./...`, `go test -race -count=1 ./...`, plus `golangci-lint` or `govulncheck` if the project uses them.
8. Security pass: use `html/template` or parameterized queries, set HTTP server timeouts, and avoid logging secrets.

## Output
The diff, table-driven tests, the commands run with their results, and notes on any exported API or go.mod change.

## Verify
- `go test -race` passes repeatedly with `-count` above 1.
- Every started goroutine has a documented exit path, checked by a test or reading.
- `go mod tidy` leaves no diff.
