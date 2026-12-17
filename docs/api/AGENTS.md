# API documentation guidance

Follow the [repository rules](../../AGENTS.md) and
[documentation rules](../AGENTS.md). Verify command arguments, default paths,
side effects, and exit codes in the [script sources](../../scripts/).
Verify report fields in the writer and use the checked-in report as an example.

Keep the roles of the published ZIP, tracked source input, and historical Lean
build receipt explicit. Describe text scans and binder classification within
their implementation scope and cite the finding for any mathematical
conclusion. Use the [locked checks](../reproduce.md#source-checks) with a
separate report output path.
