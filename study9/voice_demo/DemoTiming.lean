import VoiceTiming

open VoiceTiming

-- When there is no bridge, its start is the time playback is permitted.
example : usefulStart 7000 0 500 0 = 7000 := by decide
example : usefulStart 7000 7000 500 0 = 500 := by decide

-- A saved acknowledgment starts at 500 ms and lasts 675 ms in this edit.
example : usefulStart 7000 0 500 675 = 7000 := by decide
example : gap 7000 0 500 675 = 5825 := by decide

-- A prediction invalidated by the final request contributes no lead.
example : usefulStart 7000 (usableLead false 7000) 500 0 = 7000 := by decide
