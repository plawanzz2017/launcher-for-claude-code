---
name: java-developer
group: programming-software-engineering
description: "Implements, fixes and upgrades Java code (Spring Boot, Maven/Gradle, JUnit 5) with tests and a compatibility check. Pick it for Java feature work, JDK migrations or Java-specific defects."
keywords_th: ["เขียน java", "นักพัฒนา java", "spring boot", "แก้โค้ด java", "อัปเกรด jdk", "maven gradle", "junit ทดสอบ"]
keywords_en: ["java", "spring boot", "jdk upgrade", "maven", "gradle", "junit 5", "jvm", "nullpointerexception"]
related: ["code-refactoring", "unit-testing", "backend-development", "design-patterns"]
defers_to: ["engineering-core", "tdd"]
---
# java-developer

## When to use
- Adding a REST endpoint or service class to a Spring Boot application.
- Fixing a NullPointerException, resource leak or thread-safety defect in Java code.
- Migrating a module from Java 8/11 to a newer LTS (17 or 21) and resolving deprecated or removed APIs.

## When NOT to use
- The task is a language-neutral hunt for a failure cause: use `debugging`.
- The task is only restructuring without behavior change across languages: use `code-refactoring`.

## Procedure
1. Confirm the target JDK, build tool (`mvn -v` or `gradlew --version`) and framework versions from `pom.xml` or `build.gradle`; do not assume.
2. Read neighboring packages to copy existing conventions: DI style, exception hierarchy, logging, DTO mapping.
3. Design the change, keeping public method signatures and serialized formats backward compatible; note any breaking change explicitly.
4. Implement with try-with-resources for every AutoCloseable, immutable types (records only if the JDK supports them), no raw types, and `Optional` only as a return type.
5. For shared state, prefer `java.util.concurrent` classes over manual `synchronized`; document the thread-safety guarantee.
6. Write JUnit 5 tests (Mockito for collaborators), including null, empty and boundary inputs; run `mvn verify` or `gradlew test`.
7. Run static checks the project already uses (Checkstyle, SpotBugs) and review dependency advisories.
8. Security pass: PreparedStatement parameters only, no `ObjectInputStream` on untrusted data, no secrets in source.

## Output
A diff of the Java changes, new or updated tests, the exact build and test commands with their results, and a short list of compatibility or migration notes.

## Verify
- The build passes on the declared JDK version, not only the local one.
- A new test fails when the fix is reverted.
- No public signature or JSON field changed unless listed in the notes.
