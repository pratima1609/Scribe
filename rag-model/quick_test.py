"""Quick test of the refined gloss conversion."""
from text_to_gloss import get_text_to_gloss_converter

c = get_text_to_gloss_converter()

tests = [
    'Hello, how are you?',
    'The doctor helped my father',
    'I love my brother and sister',
    'We are walking to school',
    'She is scared and tired',
    'Wake up in the morning',
]

print('=' * 60)
print('Gloss Conversion Tests')
print('=' * 60)
for t in tests:
    glosses = c.convert_to_gloss(t)
    stats = c.get_coverage_stats(t)
    print(f'\n"{t}"')
    print(f'  Glosses: {glosses}')
    print(f'  Coverage: {stats["coverage_percentage"]:.0f}% ({stats["directly_available"]}/{stats["total_glosses"]})')

print('\n' + '=' * 60)
print('Semantic Alternatives Test')
print('=' * 60)
alts = ['crying', 'laughing', 'physician', 'automobile', 'residence']
for word in alts:
    alt = c.get_semantic_alternative(word.upper())
    print(f'{word} -> {alt}')

print('\n' + '=' * 60)
print('Available Signs Summary')
print('=' * 60)
print(f'Total available signs: {len(c.available_signs)}')
