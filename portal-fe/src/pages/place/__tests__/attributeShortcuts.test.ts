import { describe, expect, it } from 'vitest';
import { ATTRIBUTE_SHORTCUTS, applyAttributeShortcut, attributeQuery, attributeShortcutSelected, type AttributeChipId } from '../placeAttributes';

describe('visitor filter shortcuts', () => {
  it.each([
    ['stroller', { admission: 'FREE', strollerRental: 'YES' }],
    ['pets', { admission: 'FREE', pet: ['ALLOWED'], parking: 'YES' }],
    ['facilities', { barrierFree: ['WHEELCHAIR', 'ELEVATOR', 'RESTROOM'] }],
  ])('maps %s to the existing filter contract', (id, expected) => {
    const shortcut = ATTRIBUTE_SHORTCUTS.find(value => value.id === id)!;
    const initial = new Set<AttributeChipId>(['creditCard']);
    const applied = applyAttributeShortcut(initial, shortcut, true);
    expect(attributeQuery(applied)).toMatchObject({ ...expected, creditCard: 'YES' });
    expect(attributeShortcutSelected(applied, shortcut)).toBe(true);
    expect(applyAttributeShortcut(applied, shortcut, false)).toEqual(initial);
    expect(initial).toEqual(new Set(['creditCard']));
  });
  it('replaces partial pet permission and derives reset state from individual chips', () => {
    const pets = ATTRIBUTE_SHORTCUTS.find(value => value.id === 'pets')!;
    const selected = applyAttributeShortcut(new Set(['petPartial', 'wellness']), pets, true);
    expect(attributeQuery(selected)).toMatchObject({ pet: ['ALLOWED'], wellness: true });
    expect(attributeShortcutSelected(new Set(), pets)).toBe(false);
    const partial = new Set(selected); partial.delete('parking');
    expect(attributeShortcutSelected(partial, pets)).toBe(false);
  });
});
