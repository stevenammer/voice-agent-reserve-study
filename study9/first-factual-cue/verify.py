"""Recompute the browser-plus-audio times from the published normalized receipt."""
import json
from pathlib import Path

data=json.loads(Path(__file__).with_name('receipt.json').read_text())
for cell in data['cases']:
    assert cell['asset'] in ('hit','miss') and cell['browser_ms']>0
    before=cell['browser_ms']
    assert sorted(cell['decoders'])==['base.en','tiny.en']
    for decoder, score in cell['decoders'].items():
        start,end=score['cue_offset_ms'],score['cue_end_offset_ms']
        assert 0 <= start <= end <= cell['wav_duration_ms']
        print(cell['case'],cell['wording'],cell['asset'],decoder,
              round(before+start,1),round(before+end,1))
for case,wording in { (cell['case'],cell['wording']) for cell in data['cases'] }:
    hashes={cell['wav_sha256'] for cell in data['cases'] if (cell['case'],cell['wording'])==(case,wording)}
    assert len(hashes)==1, (case,wording)
