# Development contributor guide

Follow the [documentation rules](../AGENTS.md). Preserve the stable `MA-` IDs
in the [backlog](backlog.md). Give a changed status a checked revision, a
specific behavior, and an actual acceptance result. Keep source positions from
the original review distinguishable from positions in the current checkout.

Use the [locked verification steps](../reproduce.md#source-checks). Write a
new audit report to a distinct path with `--output` and record whether the
input came from the original archive or the tracked working copy. Changes to
the finding texts follow the quotation requirements in the
[findings guide](../audit/AGENTS.md).
