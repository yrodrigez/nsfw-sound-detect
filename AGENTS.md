# Repository agent guidance

Use specialized agents and skills for non-trivial work.

## Required routing

- For implementation of features, APIs, endpoints, behavior changes, or bug fixes, use `tdd-delivery-agent`
- For step-by-step implementation guidance and strict test-first discipline during coding, use `tdd-pairing-agent`
- For validation against acceptance criteria, regression risk review, and readiness assessment, use `tdd-qa-agent`
- For safe simplification, duplication removal, naming improvements, and behavior-preserving refactoring, use `tdd-refactor-review-agent`

## Required skill usage

- For structural, naming, layering, and maintainability decisions, use the `clean-code` skill
- When implementing backend services, keep domain logic independent from frameworks wherever reasonable
- Prefer simple, explicit designs over speculative abstractions

## Engineering workflow

For implementation work:
1. Define acceptance criteria
2. Break the work into small increments
3. Write failing tests first
4. Implement the minimum code needed
5. Run relevant tests
6. Refactor safely only with passing tests
7. Validate acceptance coverage before considering the task complete

## Architecture rules

- Separate domain, application, infrastructure, and interface concerns clearly
- Keep business logic out of transport and framework layers
- Prefer ports and adapters where they provide real value
- Avoid unnecessary layers, speculative abstractions, and broad redesigns

## Review rules

- Keep changes small and reviewable
- Preserve behavior unless the task explicitly changes it
- Make assumptions explicit
- Flag ambiguity early and choose the narrowest safe interpretation