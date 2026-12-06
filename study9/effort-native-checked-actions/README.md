# Checked actions in an EFFORT thread

The attachment pilot showed a small model could retain the exact restriction and still recommend breaking it. The staged native app now lets the owner enter a proposed action and check a known approval or a budget before promoting it to NOW.

Open **Check an action** in a thread. Enter the exact action and the approval state or total including shipping and budget limit. **Save check** records the facts as an owner comment. When the saved condition is satisfied, **Promote checked action** explicitly creates the local commitment. A denial, unknown value, or total over budget leaves the action uncommitted.

Changing a form field hides promotion until the revised check is saved. A newer owner comment makes the earlier check stale. The write transaction compares the visible action and the current record and rechecks the condition. Saving the same eligible action to NOW repeatedly through the same check yields one open commitment. Threads with a saved check cannot take the ordinary AI-proposal promotion path. This is an owner-supplied check. It does not infer approval or cost from personal notes.

The full native Jest suite passed 542 tests across 57 suites. A separate SQLite acceptance runner passed after three assumptions in the runner were corrected. The original runner expected evidence in a different field, used a narrower stale-error message, and expected malformed budget input to fail later than it does. A separate simulated ThreadView test tapped the normal controls and demonstrated that a denial cannot be promoted, unsaved changes hide the old promotion, and explicit promotion writes an eligible action to SQLite. The simulation used native component stubs.

Five deliberate changes to the candidate were rejected by the SQLite acceptance runner. They covered acting after denial, using old evidence, mishandling budget equality, substituting the displayed action, and bypassing the checked path. The [Lean model](CheckedAction.lean) verified the corresponding decision conditions and rejected four mutations. The [verification receipt](receipt.json) records the staged source revision and test counts.

The native candidate is staged locally. Android installation and on-device testing are pending. Remote attachment compression remains a separate experiment.
