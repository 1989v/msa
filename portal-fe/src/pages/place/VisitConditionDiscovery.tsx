import type { PlaceLang } from '../../api/placeApi';
import { ATTRIBUTE_SHORTCUTS, attributeChips, attributeShortcutSelected, type AttributeChipId, type AttributeShortcut } from './placeAttributes';

/** Uses the hub's existing condition state and handlers; no independent search or request. */
export default function VisitConditionDiscovery({ lang, selected, onToggle, onShortcut }: {
  lang: PlaceLang; selected: ReadonlySet<AttributeChipId>;
  onToggle: (id: AttributeChipId) => void; onShortcut: (shortcut: AttributeShortcut) => void;
}) {
  const labels: Record<string, string> = { stroller: '아이와 · 입장 무료·유모차 대여', pets: '반려동물과 · 입장 무료·주차', facilities: '휠체어·엘리베이터·장애인 화장실' };
  return <details name="place-hub-discovery" className="place-hub-disclosure place-visit-conditions">
    <summary aria-label={lang === 'en' ? 'Visitor conditions' : '방문 조건으로 찾기'}>{lang === 'en' ? 'Visitor conditions' : '방문 조건'}{selected.size > 0 && <span> · {selected.size}</span>}</summary>
    <div className="place-hub-disclosure-content">
      <div className="place-visit-condition-buttons" role="group" aria-label={lang === 'en' ? 'Visitor conditions' : '방문 조건'}>
        <button type="button" className={`place-chip ${selected.has('admissionFree') ? 'active' : ''}`} aria-pressed={selected.has('admissionFree')} onClick={() => onToggle('admissionFree')}>{lang === 'en' ? 'Free admission' : '입장 무료'}</button>
        {lang === 'ko' && ATTRIBUTE_SHORTCUTS.map(shortcut => <button type="button" key={shortcut.id} className={`place-chip ${attributeShortcutSelected(selected, shortcut) ? 'active' : ''}`} aria-pressed={attributeShortcutSelected(selected, shortcut)} onClick={() => onShortcut(shortcut)}>{labels[shortcut.id]}</button>)}
      </div>
      {selected.size > 0 && <div className="place-visit-condition-buttons" role="group" aria-label={lang === 'en' ? 'Remove selected conditions' : '선택한 조건 해제'}>{attributeChips(lang, selected).filter(chip => selected.has(chip.id)).map(chip => <button type="button" key={chip.id} className="place-chip active" onClick={() => onToggle(chip.id)} aria-label={lang === 'en' ? `Remove ${chip.en}` : `${chip.ko} 해제`}>{chip[lang]} ×</button>)}</div>}
      <p className="place-course-context">{lang === 'en' ? 'Free admission does not mean free rentals or parking. Check rental availability and fees before visiting.' : '입장 무료는 대여료·주차료 무료를 뜻하지 않습니다. 대여 수량과 요금은 방문 전에 확인해 주세요.'}</p>
      {lang === 'ko' && ['bfWheelchair', 'bfElevator', 'bfRestroom'].some(id => selected.has(id as AttributeChipId)) && <p className="place-course-context">휠체어·엘리베이터·화장실 정보가 있는 곳만 찾습니다. 전 구간의 휠체어 이동을 보장하지 않습니다.</p>}
      {lang === 'ko' && selected.has('petAllowed') && <p className="place-course-context">반려동물은 출입 제한 구역을 확인해 주세요.</p>}
    </div>
  </details>;
}
