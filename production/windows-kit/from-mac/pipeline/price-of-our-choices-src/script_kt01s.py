"""Windows-kit acceptance test script (not for publication). Two beats: a test card, a V4 checklist cut on 'If you can read' with reveals on spoken words, the end card."""
def B(text, shots, pause=0.42):
    return dict(text=text, shots=[s if isinstance(s, tuple) else (s, {}) for s in shots], pause=pause)

CHAPTERS = [
    dict(title='Test', beats=[
        B("This is a short acceptance test for the Windows production kit. If you can read this caption and hear this sentence, narration, captions and rendering all work.", [('g:kt01s_g01', {}), ('g:kt01s_g02', {'at': 'If you can read', 'marks': ['narration', 'captions', 'rendering']})], 0.42),
        B('This has been Two Market Ledger.', [('g:end_card_s', {})], 2.0),
    ]),
]
