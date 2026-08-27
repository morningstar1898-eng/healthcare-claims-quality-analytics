# Persistent Project Instructions

## Scope and architecture rules

1. Maintain Bronze, Silver, and Gold separation; do not bypass layers for convenience.
2. Preserve raw source values in Bronze.
3. Perform validation, cleansing, and standardization in Silver.
4. Keep analytics and business logic in Gold.
5. Prefer reusable transformations over duplicated notebook logic.
6. Use explicit schemas whenever practical.
7. Document major business rules.
8. Treat data quality as a first-class project component.
9. Respect the active phase in `BUILD_PLAN.md`; do not imply unbuilt work is complete.

## Coding rules

1. Write modular, readable Python and prefer functions over long procedural scripts.
2. Use meaningful variable names, useful type hints, and docstrings for nontrivial reusable functions.
3. Avoid unnecessary abstraction.
4. Use logging rather than excessive `print` statements in reusable code.
5. Never hard-code or commit secrets or credentials.
6. Centralize configurable paths and thresholds.

## SQL rules

1. Format SQL consistently and use descriptive aliases.
2. Avoid `SELECT *` in production-style analytical queries.
3. Comment business logic where intent is not obvious.
4. Prefer CTEs when they improve readability.
5. Do not use advanced syntax merely to demonstrate complexity.
6. Every analytics query must answer a real business question.

## Healthcare rules

1. All data must be synthetic; never use real PHI.
2. Do not claim synthetic records represent real patients.
3. Use plausible healthcare terminology and document simplifying assumptions.
4. Do not represent this project as a clinical decision-support system.

## Documentation rules

For important technical components, explain what the component does, why it exists, why the approach was chosen, its business impact, tradeoffs, and enterprise-scale considerations. Use normal professional writing. Avoid repetitive introductions, excessive buzzwords, inflated claims, fabricated performance results, unsupported ROI claims, and corporate filler.

## Testing rules

Every build phase must have acceptance tests appropriate to its executable behavior. Do not declare a phase complete solely because files were created. Test actual behavior whenever executable behavior exists, and do not add meaningless tests merely to produce a passing result.
