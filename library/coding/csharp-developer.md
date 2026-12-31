---
name: csharp-developer
group: programming-software-engineering
description: "Writes and fixes C# on .NET: async code, dependency injection, Entity Framework data access and xUnit tests. Pick it for .NET services, libraries or Windows desktop code."
keywords_th: ["เขียน c#", "แก้บั๊ก .net", "asp.net core api", "entity framework", "เขียน unit test xunit", "dependency injection", "แก้ null reference"]
keywords_en: ["ASP.NET Core", "Entity Framework Core", "xUnit", "nullable reference types", "async await Task", "dependency injection", "LINQ", "NuGet"]
related: ["desktop-application", "backend-development", "unit-testing", "mssql-specialist"]
defers_to: ["engineering-core", "tdd"]
---
# csharp-developer

## When to use
- An ASP.NET Core endpoint, worker or class library must be written or changed.
- A NullReferenceException, deadlock or EF Core query problem needs a root-cause fix.
- A .NET project needs tests, nullable annotations or package updates.

## When NOT to use
- Designing only the database schema or tuning T-SQL: use `mssql-specialist`.
- Language-neutral architecture decisions: use `software-architecture`.

## Procedure
1. Read the `.csproj` and solution files to confirm the target framework, `Nullable` setting, language version, package references and test project layout.
2. Write a failing xUnit (or the project's framework) test first, using the Arrange/Act/Assert pattern.
3. Follow existing conventions; register services through dependency injection with the correct lifetime (scoped for `DbContext`, no scoped service captured by a singleton).
4. Use async end to end: `async Task`, pass `CancellationToken`, never block with `.Result` or `.Wait()`, avoid `async void` except event handlers.
5. For EF Core: use parameterized LINQ, `AsNoTracking` for read-only queries, avoid N+1 by `Include` or projection, and add migrations only through reviewed files, never against a production database.
6. Dispose `IDisposable` resources with `using`; validate inputs; return specific exceptions or `ProblemDetails`; keep connection strings and keys in configuration or a secret store, not source.
7. Run `dotnet build`, `dotnet test` and any analyzers configured in the repo.
8. Summarize public API or schema changes.

## Output
A diff with tests, the `dotnet` commands run with results, and a note on migrations or package changes.

## Verify
- `dotnet build` shows no new warnings under the project's analyzer settings, and `dotnet test` passes.
- The new test fails on the old code.
- No blocking async calls, string-built SQL or committed secrets appear in the diff.
