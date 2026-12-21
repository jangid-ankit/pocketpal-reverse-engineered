"""Split the canonical narration into plain-text TTS inputs; no dependencies."""
from pathlib import Path
import re

root = Path(__file__).resolve().parent
text = (root / 'PocketPal-iOS-Narration.txt').read_text(encoding='utf-8')
starts = list(re.finditer(r'^Chapter [a-z]+\. .+$', text, re.MULTILINE))
assert len(starts) == 18, 'Expected eighteen chapters; review the listening map if changing this.'
output = root / 'chapters'
output.mkdir(exist_ok=True)
for i, match in enumerate(starts):
    end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
    chapter = text[match.start():end].strip()
    if i == 0:
        chapter = text[:match.start()].strip() + '\n\n' + chapter
    (output / f'{i + 1:02d}.txt').write_text(chapter + '\n', encoding='utf-8')
    words = len(chapter.split())
    print(f'{i + 1:02d}: {words} words, about {words / 145:.1f} minutes')
print(f'Total: {len(text.split())} words, about {len(text.split()) / 145:.1f} minutes, excluding pauses.')
