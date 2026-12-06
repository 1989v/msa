import { useState } from 'react';
import axios from 'axios';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { CONCEPT_PATH, conceptValidation, previewConcepts, saveConcepts, type AssignmentType, type ConceptMenuPage, type ConceptSnapshot, type SearchConcept } from '@/api/cafeSearchConcepts';
import { Pager, SELECT, Status, forbidden, useRanking, useUnsaved } from './shared';

const MATCH_LABEL = { EXACT: '정확', SIMILAR: '유사', RELATED: '연관' };
const REASON_LABEL = { EXACT_NAME: '정확 일치', REGISTERED_ALIAS: '등록 별칭', SIMILAR: '유사', RELATED: '연관' };
export function CafeSearchConcepts() {
  const remote = useRanking<ConceptSnapshot>(CONCEPT_PATH);
  const [draft, setDraft] = useState<ConceptSnapshot | null>(null);
  const [selectedId, setSelectedId] = useState('');
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  const [menuQuery, setMenuQuery] = useState(''); const [query, setQuery] = useState('');
  const [unassigned, setUnassigned] = useState(true); const [page, setPage] = useState(0);
  const [previewQuery, setPreviewQuery] = useState(''); const [preview, setPreview] = useState<ConceptMenuPage | null>(null);
  const [previewBusy, setPreviewBusy] = useState(false); const [previewError, setPreviewError] = useState('');
  const snapshot = draft ?? remote.data;
  const concepts = snapshot?.concepts ?? [];
  const selected = concepts.find(item => item.id === selectedId);
  const menus = useRanking<ConceptMenuPage>(`${CONCEPT_PATH}/menus`, new URLSearchParams({ q: query, unassigned: String(unassigned), page: String(page), size: '30' }));
  const validation = conceptValidation(concepts) || ((snapshot?.excludedDrinkKeys?.length ?? 0) > 200 ? '연결 제외 메뉴는 최대 200개입니다.' : '');
  useUnsaved(draft !== null);
  const change = (items: SearchConcept[]) => { if (snapshot) { setDraft({ ...snapshot, concepts: items }); setNotice(''); } };
  const update = (next: SearchConcept) => change(concepts.map(item => item.id === selectedId ? next : item));
  const failure = (error: unknown) => {
    const status = axios.isAxiosError(error) ? error.response?.status : undefined;
    if (status === 403) forbidden();
    return status === 409 ? '중복 항목 또는 다른 관리자의 변경이 있습니다. 초안은 보존됩니다. 최신 사전을 다시 조회해 확인하세요.' : status === 400 ? '입력값을 확인하세요. 이름·별칭·연결 키의 중복은 저장할 수 없습니다.' : '처리 결과를 확인하지 못했습니다. 최신 사전을 조회해 반영 여부를 확인하세요.';
  };
  const save = async () => {
    if (!draft || validation || busy) return;
    setBusy(true); setNotice('');
    try { await saveConcepts(draft); setDraft(null); await remote.reload(); await menus.reload(); setPreview(null); setNotice('메뉴 검색 사전을 저장했습니다. 검색 미리보기를 다시 실행하세요.'); }
    catch (error) { setNotice(failure(error)); }
    finally { setBusy(false); }
  };
  const link = (drinkKey: string, matchType: AssignmentType | '') => {
    if (!selected && matchType) return;
    if (snapshot) setDraft({ ...snapshot, excludedDrinkKeys: matchType ? (snapshot.excludedDrinkKeys ?? []).filter(key => key !== drinkKey) : [...new Set([...(snapshot.excludedDrinkKeys ?? []), drinkKey])], concepts: concepts.map(item => ({ ...item, assignments: [...item.assignments.filter(a => a.drinkKey !== drinkKey), ...(matchType && item.id === selectedId ? [{ drinkKey, matchType }] : [])] })) });
  };
  return <div className="min-w-0 space-y-4">
    <Card className="space-y-3 p-4">
      <h2 className="font-semibold">메뉴 검색 사전</h2>
      <p className="text-sm text-muted-foreground">대표 메뉴와 별칭, 브랜드의 실제 메뉴 연결을 관리합니다. 원문 메뉴명은 유지하며 변경은 전체 저장 후 검색에 반영됩니다.</p>
      <Status {...remote} />
      <div className="flex flex-wrap gap-3"><Button disabled={!draft || !!validation || busy || remote.loading || !!remote.error} onClick={() => void save()}>사전 전체 저장</Button><Button variant="outline" disabled={busy} onClick={() => { if (!draft || window.confirm('미저장 변경을 버리고 최신 사전을 불러올까요?')) { setDraft(null); setNotice(''); void remote.reload(); } }}>최신 사전 다시 조회</Button><span className="text-sm">버전 {snapshot?.revision ?? '—'} · 대표 메뉴 {concepts.length}개 {draft && '· 미저장 변경'}</span></div>
      {validation && <p role="alert">{validation}</p>}<p role="status">{notice}</p>
    </Card>
    <fieldset disabled={!snapshot || busy || remote.loading || !!remote.error} className="grid min-w-0 gap-4 lg:grid-cols-2">
      <Card className="min-w-0 space-y-4 p-4">
        <h3 className="font-semibold">대표 메뉴·별칭</h3>
        <label className="block text-sm">편집할 대표 메뉴<select className={`mt-1 block w-full ${SELECT}`} value={selectedId} onChange={e => setSelectedId(e.target.value)}><option value="">선택하세요</option>{concepts.map(c => <option key={c.id} value={c.id}>{c.label} · 연결 {c.assignments.length}개</option>)}</select></label>
        <Button variant="outline" onClick={() => { const id = crypto.randomUUID(); change([...concepts, { id, label: '새 대표 메뉴', aliases: [], relatedAliases: [], assignments: [] }]); setSelectedId(id); }}>대표 메뉴 추가</Button>
        {selected && <><p className="break-all text-xs text-muted-foreground">ID: {selected.id}</p><label className="block text-sm">대표 메뉴 이름<Input value={selected.label} maxLength={100} onChange={e => update({ ...selected, label: e.target.value })} /></label><label className="flex gap-2 text-sm"><input type="checkbox" checked={selected.searchVisible !== false} onChange={e => update({ ...selected, searchVisible: e.target.checked })} />검색 사전 노출</label><p className="text-xs text-muted-foreground">끄면 사전을 통한 자동완성과 유사·연관 확장을 숨깁니다. 실제 원문 메뉴명 검색은 유지됩니다.</p><label className="block text-sm">검색 우선순위<Input type="number" min={-1000} max={1000} step={1} value={selected.searchPriority ?? 0} onChange={e => update({ ...selected, searchPriority: Number(e.target.value) })} /></label><p className="text-xs text-muted-foreground">같은 일치 등급 안에서 큰 값이 먼저 표시됩니다. 정확 일치가 항상 우선합니다.</p><Aliases title="유사 검색 별칭" values={selected.aliases} change={aliases => update({ ...selected, aliases })} /><Aliases title="검색 의도 별칭" values={selected.queryAliases ?? []} change={queryAliases => update({ ...selected, queryAliases })} /><p className="text-xs text-muted-foreground">검색 의도 별칭은 대표 메뉴를 찾는 데만 사용하며, 해당 원문 이름의 음료를 같은 메뉴로 연결하지 않습니다.</p><Aliases title="연관 검색 별칭" values={selected.relatedAliases} change={relatedAliases => update({ ...selected, relatedAliases })} /><h4 className="text-sm font-medium">연결된 실제 메뉴 {selected.assignments.length}개</h4><ul className="space-y-2">{selected.assignments.map(a => <li className="flex flex-wrap items-center gap-2 text-sm" key={a.drinkKey}><span className="min-w-0 break-all">{a.drinkKey}</span><select aria-label={`${a.drinkKey} 분류`} className={SELECT} value={a.matchType} onChange={e => link(a.drinkKey, e.target.value as AssignmentType)}><option value="SIMILAR">유사</option><option value="RELATED">연관</option></select><Button size="sm" variant="ghost" onClick={() => link(a.drinkKey, '')}>연결 해제</Button></li>)}</ul>{selected.assignments.length === 0 && <p className="text-sm text-muted-foreground">연결된 실제 메뉴가 없습니다.</p>}</>}
      </Card>
      <Card className="min-w-0 space-y-3 p-4">
        <h3 className="font-semibold">브랜드 실제 메뉴 찾기</h3>
        <form className="flex flex-wrap items-end gap-2" onSubmit={e => { e.preventDefault(); setQuery(menuQuery); setPage(0); }}><label className="min-w-0 flex-1 text-sm">원문 메뉴명 검색<Input value={menuQuery} onChange={e => setMenuQuery(e.target.value)} /></label><Button variant="outline" type="submit">메뉴 조회</Button></form>
        <label className="flex gap-2 text-sm"><input type="checkbox" checked={unassigned} onChange={e => { setUnassigned(e.target.checked); setPage(0); }} />저장된 사전의 미분류 메뉴만</label>
        <p className="text-xs text-muted-foreground">대표 메뉴를 선택하고 연결하면 기존 연결은 교체됩니다. 미분류 필터는 저장된 사전 기준입니다.</p><Status {...menus} />
        <ul className="space-y-3">{!menus.loading && !menus.error && menus.data?.content.map(row => { const current = concepts.find(c => c.assignments.some(a => a.drinkKey === row.drinkKey)) ?? (!(snapshot?.excludedDrinkKeys ?? []).includes(row.drinkKey) ? concepts.find(c => c.id === row.conceptId) : undefined); const assignment = current?.assignments.find(a => a.drinkKey === row.drinkKey); return <li key={row.drinkKey} className="space-y-2 border-t border-border pt-3 text-sm"><p className="break-words font-medium">{row.brandName} / {row.menuName}</p><p className="text-xs text-muted-foreground">{row.temperature ?? '온도 미표시'} · {row.sizeLabel ?? '사이즈 미표시'} · {current ? `${current.label} (${assignment ? MATCH_LABEL[assignment.matchType] : row.matchType ? MATCH_LABEL[row.matchType] : '자동'})` : '미분류'}</p><p className="break-all text-xs text-muted-foreground">{row.drinkKey}</p><div className="flex flex-wrap gap-2"><Button size="sm" variant="outline" disabled={!selected} onClick={() => link(row.drinkKey, 'SIMILAR')}>선택 대표 메뉴에 유사 연결</Button><Button size="sm" variant="outline" disabled={!selected} onClick={() => link(row.drinkKey, 'RELATED')}>연관 연결</Button>{current && <Button size="sm" variant="ghost" onClick={() => link(row.drinkKey, '')}>연결 해제</Button>}</div></li>; })}</ul>
        {!menus.loading && !menus.error && menus.data?.totalElements === 0 && <p>조건에 맞는 실제 메뉴가 없습니다.</p>}
        <Pager page={page} total={menus.data?.totalElements ?? 0} size={30} move={setPage} />
      </Card>
    </fieldset>
    <Card className="space-y-3 p-4"><h3 className="font-semibold">저장된 검색 사전 미리보기</h3><p className="text-sm text-muted-foreground">정확·유사·연관 결과에 브랜드 원문 메뉴명을 표시합니다. 미저장 변경은 반영되지 않습니다.</p><form className="flex flex-wrap items-end gap-2" onSubmit={async e => { e.preventDefault(); setPreviewBusy(true); setPreview(null); setPreviewError(''); try { setPreview(await previewConcepts(previewQuery)); } catch (error) { setPreviewError(failure(error)); } finally { setPreviewBusy(false); } }}><label className="min-w-0 flex-1 text-sm">미리보기 검색어<Input required value={previewQuery} onChange={e => setPreviewQuery(e.target.value)} /></label><Button variant="outline" disabled={previewBusy} type="submit">검색 미리보기</Button></form>{previewBusy && <p role="status">검색하는 중…</p>}{previewError && <p role="alert">{previewError}</p>}{preview && <><p className="text-sm">전체 {preview.totalElements}행 · 표시 {preview.content.length}행</p>{(['EXACT_NAME', 'REGISTERED_ALIAS', 'SIMILAR', 'RELATED'] as const).map(type => <section className="space-y-2" key={type}><h4 className="font-medium">{REASON_LABEL[type]}</h4><ul className="space-y-2 text-sm">{preview.content.filter(row => (row.matchReason ?? (row.matchType === 'EXACT' ? 'EXACT_NAME' : row.matchType)) === type).map(row => <li key={row.drinkKey} className="break-words">{row.brandName} / {row.menuName} · {row.temperature} · {row.sizeLabel}<span className="block break-all text-xs text-muted-foreground">{row.drinkKey}</span></li>)}</ul>{!preview.content.some(row => (row.matchReason ?? (row.matchType === 'EXACT' ? 'EXACT_NAME' : row.matchType)) === type) && <p className="text-sm text-muted-foreground">표시할 결과 없음</p>}</section>)}</>}</Card>
  </div>;
}
function Aliases({ title, values, change }: { title: string; values: string[]; change: (values: string[]) => void }) {
  const [value, setValue] = useState('');
  return <fieldset className="space-y-2"><legend className="text-sm font-medium">{title}</legend><div className="flex flex-wrap items-end gap-2"><label className="min-w-0 flex-1 text-sm">{title} 입력<Input value={value} onChange={e => setValue(e.target.value)} /></label><Button size="sm" variant="outline" disabled={!value.trim()} onClick={() => { change([...values, value.trim()]); setValue(''); }}>별칭 추가</Button></div><ul className="flex flex-wrap gap-2">{values.map((alias, i) => <li key={`${alias}-${i}`} className="flex max-w-full items-center gap-1 rounded-md border border-border px-2 text-sm"><span className="break-all">{alias}</span><Button size="sm" variant="ghost" aria-label={`${alias} 별칭 삭제`} onClick={() => change(values.filter((_, index) => i !== index))}>삭제</Button></li>)}</ul></fieldset>;
}
