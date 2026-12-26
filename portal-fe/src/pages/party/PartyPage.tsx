import { useSeo } from '../../seo/useSeo';
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate, useParams } from 'react-router-dom';
import { gamePath } from '../../seo/copy.mjs';
import { displayTitle, getGameLang, listGames, type GameSummary } from '../../api/gameApi';
import { isLoggedIn } from '../../auth/auth';
import {
  castBallot,
  fetchRosters,
  openVote,
  saveFriendGroup,
  setRosterOptIn,
  type FriendGroup,
  type SeatAuth,
  type VoteView,
} from '../../api/partyApi';
import { PARTY_MODES, writeParty, type PartyMode } from '../games/party';
import {
  candidates,
  isInteractive,
  randomFrom,
  votingApplies,
  type Branch,
  type PartyGame,
} from './gameChoice';
import { encodeQr, qrDisplayGeometry, qrSvgPath } from './qr';
import {
  canStart,
  fromGroup,
  MAX_WEIGHT,
  players,
  setMode,
  setPick,
  setWeight,
  toHandoff,
  toggle,
  type RoundConfig,
} from './roundConfig';
import { inviteLink } from './partyRelay';
import { parseInvitation, queryInvitation, shareInvitation } from './invitation';
import InviteEntry from './InviteEntry';
import { usePartyRoom } from './usePartyRoom';
import './party.css';

/**
 * 파티 세션 (ADR-0092) — 친구끼리 뭔가 정할 때 여는 자리.
 *
 * 한 화면이 두 역할을 한다. `/party` 는 **방장**, `/party/:room` 은 **참가자**다.
 * 방장은 명부를 만들고 게임을 정하고 시작하며, 참가자는 명부에서 자기 이름을 고르고 기다린다.
 *
 * **이름은 서버로 가지 않는다.** 명부는 방장 기기에서 릴레이를 거쳐 참가자에게 전달될 뿐이고,
 * 릴레이는 `d` 를 열어보지 않는다. 계정 저장을 켠 사람의 친구 그룹만 서버에 남는다.
 */

/** 방 자리 수 — 명부 상한(12)에 관전 여유를 더한다. 릴레이 상한은 20 */
const SEATS = 16;

const MANUAL_GROUP = -1;

type Phase = 'setup' | 'branch' | 'vote' | 'ready';

export default function PartyPage({ invitationRoot = false }: { invitationRoot?: boolean }) {
  const { room: roomParam } = useParams<{ room?: string }>();
  const location = useLocation();
  const invitation = roomParam !== undefined ? parseInvitation(roomParam) : queryInvitation(location.search);
  const invalid = invitation.kind === 'invalid' || (invitationRoot && invitation.kind === 'none');
  const isHost = !invalid && invitation.kind === 'none' && !invitationRoot;
  const joinCode = invitation.kind === 'join' ? invitation.code : null;
  const navigate = useNavigate();
  const lang = getGameLang();
  useSeo({ title: lang === 'en' ? 'Play with friends | 1989v Games' : '친구와 함께하기 | 1989v 게임', lang, canonical: null, noindex: true });

  const net = usePartyRoom();
  const { room, host, join, leave, shareRoster, claimName, startRound } = net;

  const [games, setGames] = useState<PartyGame[]>([]);
  const [titles, setTitles] = useState<Record<string, string>>({});
  const [groups, setGroups] = useState<FriendGroup[]>([]);
  const [optedIn, setOptedIn] = useState(false);
  const [groupId, setGroupId] = useState<number>(MANUAL_GROUP);
  const [manualText, setManualText] = useState('');
  const [config, setConfig] = useState<RoundConfig>(() => fromGroup([]));
  const [phase, setPhase] = useState<Phase>('setup');
  const [branch, setBranch] = useState<Branch>('pick');
  const [vote, setVote] = useState<VoteView | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [copyFailed, setCopyFailed] = useState(false);
  const inviteInput = useRef<HTMLInputElement>(null);
  const copyTimer = useRef<number | undefined>(undefined);
  const sessionGeneration = useRef(0);
  const copyRequest = useRef(0);
  const voteGeneration = useRef<number | null>(null);
  const votePendingRef = useRef(false);
  const [votePending, setVotePending] = useState(false);
  const resetSession = useCallback(() => {
    sessionGeneration.current += 1;
    copyRequest.current += 1;
    votePendingRef.current = false;
    window.clearTimeout(copyTimer.current);
    setCopied(false);
    setCopyFailed(false);
    setVotePending(false);
    voteGeneration.current = null;
    setVote(null);
    setPhase('setup');
    setNotice(null);
  }, []);

  // Invalidate before passive winner effects can consume a previous room's vote.
  useLayoutEffect(() => {
    resetSession();
    return () => {
      sessionGeneration.current += 1;
      copyRequest.current += 1;
      window.clearTimeout(copyTimer.current);
    };
  }, [resetSession, isHost, joinCode, invalid, room.room, room.seat, room.token, room.connected, room.lost]);

  const signedIn = isLoggedIn();
  const startedRef = useRef(false);

  /* 방은 화면에 들어오는 즉시 연다 — 설정하는 동안 사람들이 들어와 있게 하려면
     초대 링크가 먼저 있어야 한다. 방장/참가자 각각 한 번만 붙는다. */
  const opened = useRef<string | null>(null);
  useEffect(() => {
    const target = isHost ? 'host' : joinCode;
    if (!target || opened.current === target) return;
    opened.current = target;
    startedRef.current = false;
    if (isHost) host(SEATS);
    else join(joinCode!);
    // StrictMode tears down sockets between effect setups; allow the new setup to open.
    // Route changes also leave the old room before a corrected or invalid invitation.
    return () => { opened.current = null; leave(); };
  }, [host, isHost, join, joinCode, leave]);

  /* 카탈로그에서 명부 규약을 구현한 게임을 받아 온다 — 목록을 하드코딩하면
     새 게임이 붙어도 여기 손대기 전까지 안 보인다 */
  useEffect(() => {
    listGames({ size: 200 })
      .then((page) => {
        setGames(page.content.map((g) => ({ slug: g.slug, title: displayTitle(g, lang), tags: g.tags })));
        setTitles(
          Object.fromEntries(page.content.map((g: GameSummary) => [g.slug, displayTitle(g, lang)])),
        );
      })
      .catch(() => setNotice('게임 목록을 불러오지 못했습니다. 새로고침해 주세요.'));
  }, [lang]);

  useEffect(() => {
    if (!isHost || !signedIn) return;
    fetchRosters()
      .then((r) => {
        setOptedIn(r.optedIn);
        setGroups(r.groups);
      })
      .catch(() => undefined);
  }, [isHost, signedIn]);

  /* 명부가 바뀌면 방에 다시 뿌린다 — 늦게 들어온 사람도 같은 목록을 본다 */
  const names = useMemo(() => players(config).map((e) => e.alias), [config]);
  useEffect(() => {
    if (isHost && room.room) shareRoster(names);
    // shareRoster 는 소켓 전송이라 의존성에 넣으면 매 렌더 재전송이 된다
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isHost, room.room, names.join('')]);

  const applyGroup = (id: number) => {
    setGroupId(id);
    const group = groups.find((g) => g.id === id);
    if (group) setConfig(fromGroup([...new Set(group.aliases)].slice(0, 12)));
    else setConfig(fromGroup([...new Set(manualText.split(/[\n,]/).map((s) => s.trim()).filter(Boolean))].slice(0, 12)));
  };

  const applyManual = (text: string) => {
    setManualText(text);
    const list = [...new Set(text.split(/[\n,]/).map((s) => s.trim()).filter(Boolean))].slice(0, 12);
    setConfig((prev) => {
      // 이미 켜고 끈 것과 비율은 이름이 같으면 유지한다 — 오타 하나 고쳤다고 초기화되면 안 된다
      const kept = new Map(prev.entries.map((e) => [e.alias, e]));
      return {
        ...prev,
        entries: list.map((alias) => kept.get(alias) ?? { alias, included: true, weight: 1 }),
      };
    });
  };

  /* ── 게임 선정 ─────────────────────────────────────────── */

  const pool = useMemo(() => candidates(games, branch), [games, branch]);

  const beginRound = useCallback(
    (slug: string) => {
      if (startedRef.current) return;
      const handoff = toHandoff(config, room.room ?? undefined);
      const saved = writeParty(slug, handoff.names, handoff.mode, {
        pick: handoff.pick,
        weights: handoff.weights,
        room: handoff.room,
      });
      if (!saved) { setNotice('추첨을 저장하지 못했습니다. 기기 저장을 허용하고 다시 시도하세요.'); return; }
      startedRef.current = true;
      startRound({ game: slug, ...handoff });
      navigate(gamePath(lang, `/games/${slug}`));
    },
    [config, lang, navigate, room.room, startRound],
  );

  const seatAuth: SeatAuth | null =
    room.room && room.seat >= 0 && room.token
      ? { room: room.room, seat: room.seat, token: room.token }
      : null;

  const beginVote = async () => {
    if (!seatAuth || !room.connected || room.lost || votePendingRef.current) return;
    const slugs = pool.map((g) => g.slug);
    if (slugs.length < 2) {
      setNotice('투표에 올릴 참여형 게임이 둘 이상이어야 합니다.');
      return;
    }
    const generation = sessionGeneration.current;
    votePendingRef.current = true;
    setVotePending(true);
    try {
      const result = await openVote(seatAuth, slugs);
      if (generation !== sessionGeneration.current) return;
      voteGeneration.current = generation;
      setVote(result);
      setPhase('vote');
    } catch {
      if (generation === sessionGeneration.current) setNotice('투표를 열지 못했습니다.');
    } finally {
      if (generation === sessionGeneration.current) {
        votePendingRef.current = false;
        setVotePending(false);
      }
    }
  };

  const submitBallot = async (slug: string) => {
    if (!seatAuth || !room.connected || room.lost || votePendingRef.current) return;
    const generation = sessionGeneration.current;
    votePendingRef.current = true;
    setVotePending(true);
    try {
      const result = await castBallot(seatAuth, slug);
      if (generation === sessionGeneration.current) {
        voteGeneration.current = generation;
        setVote(result);
      }
    } catch {
      if (generation === sessionGeneration.current) setNotice('투표하지 못했습니다. 다시 시도해 주세요.');
    } finally {
      if (generation === sessionGeneration.current) {
        votePendingRef.current = false;
        setVotePending(false);
      }
    }
  };

  /* 투표가 마감되면 방장이 그 게임으로 판을 연다 — 참가자는 start 메시지로 따라온다 */
  useEffect(() => {
    if (voteGeneration.current === sessionGeneration.current && isHost && room.connected && !room.lost && vote && !vote.open && vote.winner) beginRound(vote.winner);
  }, [beginRound, isHost, room.connected, room.lost, vote]);

  /* 참가자: 방장이 판을 열면 인계를 기록하고 게임으로 간다 */
  useEffect(() => {
    if (isHost || invalid || !room.cfg || startedRef.current) return;
    const cfg = room.cfg as {
      game?: string;
      names?: string[];
      mode?: PartyMode;
      pick?: number;
      weights?: number[];
      room?: string;
    };
    if (!cfg.game) return;
    const saved = writeParty(cfg.game, cfg.names ?? [], cfg.mode ?? 'last', {
      pick: cfg.pick,
      weights: cfg.weights,
      room: cfg.room ?? room.room ?? undefined,
    });
    if (!saved) { setNotice('추첨을 저장하지 못했습니다. 기기 저장을 허용하고 다시 입장하세요.'); return; }
    startedRef.current = true;
    navigate(gamePath(lang, `/games/${cfg.game}`));
  }, [isHost, invalid, lang, navigate, room.cfg, room.room]);

  /* ── 그리기 ────────────────────────────────────────────── */

  const link = room.room ? inviteLink(room.room) : '';
  const qr = useMemo(() => {
    if (!link) return null;
    try {
      const grid = encodeQr(link);
      return { ...qrDisplayGeometry(grid.length), path: qrSvgPath(grid) };
    } catch {
      return null;
    }
  }, [link]);

  const copyLink = async () => {
    const generation = sessionGeneration.current;
    const request = ++copyRequest.current;
    const current = () => generation === sessionGeneration.current && request === copyRequest.current;
    setCopied(false);
    setCopyFailed(false);
    window.clearTimeout(copyTimer.current);
    try {
      await navigator.clipboard.writeText(link);
      if (!current()) return;
      setCopied(true);
      copyTimer.current = window.setTimeout(() => { if (current()) setCopied(false); }, 1600);
    } catch {
      if (current()) setCopyFailed(true);
    }
  };

  const shareLink = async () => {
    const result = await shareInvitation(link);
    if (result === 'failed') setNotice('공유하지 못했습니다. 링크 복사를 이용하세요.');
  };

  const saveGroup = async () => {
    const name = window.prompt('이 그룹을 뭐라고 부를까요?');
    if (!name) return;
    try {
      const saved = await saveFriendGroup({ name, aliases: config.entries.map((e) => e.alias) });
      setGroups((prev) => [...prev.filter((g) => g.id !== saved.id), saved]);
      setGroupId(saved.id);
      setNotice(`「${saved.name}」 저장했습니다.`);
    } catch {
      setNotice('저장하지 못했습니다. 같은 이름의 그룹이 있는지 확인해 주세요.');
    }
  };

  const toggleOptIn = async (enabled: boolean) => {
    try {
      const r = await setRosterOptIn(enabled);
      setOptedIn(r.optedIn);
      setGroups(r.groups);
      if (!enabled) setNotice('계정 저장을 껐습니다. 서버에 있던 그룹은 지웠습니다.');
    } catch {
      setNotice('설정을 바꾸지 못했습니다.');
    }
  };

  useEffect(() => {
    if (copyFailed) { inviteInput.current?.focus(); inviteInput.current?.select(); }
  }, [copyFailed]);

  const retryRoom = () => {
    startedRef.current = false;
    resetSession();
    if (isHost) host(SEATS);
    else if (joinCode) join(joinCode);
  };

  const myName = room.seat >= 0 ? room.roster.taken[room.seat] : undefined;

  return (
    <div className="party-page kh-arcade">
      <header className="party-header">
        <h1>내기용 게임</h1>
        <p>{isHost ? '링크나 QR 코드로 친구를 초대하고, 함께할 게임을 고르세요.' : '참가할 이름을 고르세요.'}</p>
      </header>

      {invalid && <p className="party-alert" role="alert">초대 코드 형식이 올바르지 않습니다. 6자리 코드를 다시 입력하세요.</p>}
      {(!isHost || invalid) && <section aria-label="초대 코드 수정"><InviteEntry lang={lang} onJoin={(code) => {
        if (code === joinCode) retryRoom();
        else navigate(gamePath(lang, `/party/${code}`));
      }} /></section>}
      {!invalid && room.error && <p className="party-alert" role="alert">{room.error}</p>}
      {!invalid && room.lost && (
        <p className="party-alert" role="alert">
          방과 연결이 끊겼습니다. {isHost ? '새 방을 열어 다시 초대하세요.' : '다시 입장한 뒤 이름을 골라 주세요.'}
        </p>
      )}
      {!invalid && (room.lost || (room.error && !room.connected)) && <button type="button" className="party-copy" onClick={retryRoom}>{isHost ? '새 방 만들기' : '다시 입장하기'}</button>}
      {notice && <p className="party-notice" role="status">{notice}</p>}

      {/* 초대 — 방 코드는 설정하는 내내 보인다. 나중에 보여 주면 그때까지 아무도 못 들어온다 */}
      {!invalid && !room.lost && !(room.error && !room.connected) && <section className="party-invite" aria-label="초대">
        {room.room && room.connected ? (
          <>
            <div className="party-code-block">
              <span className="party-code-label">방 코드</span>
              <strong className="party-code">{room.room}</strong>
              <button type="button" className="party-copy" onClick={copyLink}>
                {copied ? '복사됨' : '링크 복사'}
              </button>
              {typeof navigator.share === 'function' && <button type="button" className="party-copy" onClick={shareLink}>공유</button>}
              <a className="party-link" href={link}>{link}</a>
              {copied && <span role="status">초대 링크를 복사했습니다.</span>}
              {copyFailed && <div><p role="status">복사가 막혀 있습니다. 아래 초대 링크를 선택해 직접 복사하세요.</p><label>초대 링크 직접 복사<input ref={inviteInput} className="party-invite-url" value={link} readOnly onFocus={(e) => e.currentTarget.select()} /></label></div>}
            </div>
            {qr && (
              <svg
                className="party-qr"
                viewBox={qr.viewBox}
                width={qr.pixels}
                height={qr.pixels}
                style={{ width: qr.pixels, height: qr.pixels }}
                shapeRendering="crispEdges"
                role="img"
                aria-label="초대 링크 QR"
              >
                <rect x={qr.x} y={qr.y} width={qr.span} height={qr.span} fill="#fff" />
                <path d={qr.path} fill="#000" />
              </svg>
            )}
          </>
        ) : (
          <p className="party-status">{isHost ? '방을 여는 중…' : room.error ? '코드를 수정해 다시 입장하세요.' : '초대 방에 연결 중…'}</p>
        )}
      </section>}

      {/* 자리 — 누가 들어와 어떤 이름을 골랐는지.
          방장 혼자일 때는 그리지 않는다: 「들어온 사람 0」 한 줄이 카드 하나를 차지해
          390px 화면에서 정작 할 일(명부)이 접힌 아래로 밀린다(실측). */}
      {(room.occupied.length > 1 || !isHost) && (
      <section className="party-seats" aria-label="참가자">
        <h2>입장한 친구 {room.occupied.length}명</h2>
        <ul>
          {room.occupied.map((seat) => (
            <li key={seat} className={seat === room.seat ? 'me' : ''}>
              <span className="party-seat-no">{seat + 1}</span>
              <span className="party-seat-name">{room.roster.taken[seat] ?? '이름 고르는 중…'}</span>
              {seat === 0 && <span className="party-seat-tag">방장</span>}
            </li>
          ))}
        </ul>
      </section>
      )}

      {!isHost && (
        <section className="party-claim" aria-label="이름 고르기">
          <h2>{myName ? `${myName} 님으로 참가` : '목록에서 내 이름을 고르세요'}</h2>
          {room.roster.names.length === 0 ? (
            <p className="party-status">방장이 참가자를 입력하는 중…</p>
          ) : (
            <div className="party-name-grid">
              {room.roster.names.map((name) => {
                const takenBy = Object.entries(room.roster.taken).find(([, v]) => v === name)?.[0];
                const mine = takenBy !== undefined && Number(takenBy) === room.seat;
                return (
                  <button
                    key={name}
                    type="button"
                    className={`party-name-btn ${mine ? 'mine' : ''}`}
                    aria-pressed={mine}
                    disabled={!room.connected || room.lost || (takenBy !== undefined && !mine)}
                    onClick={() => claimName(name)}
                  >
                    {name}
                  </button>
                );
              })}
            </div>
          )}
          {vote && (
            <VotePanel vote={vote} titles={titles} onCast={submitBallot} disabled={votePending || !room.connected || room.lost} />
          )}
          <p className="party-status">방장이 시작하면 자동으로 넘어갑니다.</p>
        </section>
      )}

      {isHost && phase === 'setup' && (
        <section className="party-roster" aria-label="참가자 설정">
          <h2>참가자</h2>

          {signedIn ? (
            <div className="party-group-row">
              <label>
                <span className="party-field-label">친구 그룹</span>
                <select value={groupId} onChange={(e) => applyGroup(Number(e.target.value))}>
                  <option value={MANUAL_GROUP}>직접 입력</option>
                  {groups.map((g) => (
                    <option key={g.id} value={g.id}>
                      {g.name} ({g.aliases.length})
                    </option>
                  ))}
                </select>
              </label>
              <label className="party-optin">
                <input
                  type="checkbox"
                  checked={optedIn}
                  onChange={(e) => toggleOptIn(e.target.checked)}
                />
                <span>이 계정에 그룹 저장</span>
              </label>
              {optedIn && config.entries.length > 0 && (
                <button type="button" className="party-ghost" onClick={saveGroup}>
                  참가자 목록을 그룹으로 저장
                </button>
              )}
            </div>
          ) : (
            <p className="party-status">
              로그인하면 친구 그룹을 저장할 수 있어요. 로그인 없이도 이름을 입력해 시작할 수 있어요.
            </p>
          )}

          {groupId === MANUAL_GROUP && (
            <label className="party-manual">
              <span className="party-field-label">이름 (줄바꿈 또는 쉼표)</span>
              <textarea
                rows={4}
                value={manualText}
                onChange={(e) => applyManual(e.target.value)}
                aria-describedby="party-name-help"
                placeholder={'민수\n영희\n철수'}
              />
            </label>
          )}

          <p id="party-name-help" className="party-status">참가자 {config.entries.length}/12명 · 같은 이름은 한 번만 추가됩니다.</p>

          {config.entries.length > 0 && (
            <>
              {/* 그룹에서 뺀다고 그룹이 바뀌지는 않는다 — 이번 판에서만이다 */}
              <ul className="party-entries">
                {config.entries.map((entry, i) => (
                  <li key={entry.alias} className={entry.included ? '' : 'out'}>
                    <label className="party-entry-name">
                      <input
                        type="checkbox"
                        checked={entry.included}
                        onChange={() => setConfig((c) => toggle(c, i))}
                      />
                      <span>{entry.alias}</span>
                    </label>
                    <span className="party-weight">
                      <button
                        type="button"
                        aria-label={`${entry.alias} 비율 낮추기`}
                        onClick={() => setConfig((c) => setWeight(c, i, entry.weight - 1))}
                        disabled={!entry.included || entry.weight <= 1}
                      >
                        −
                      </button>
                      <b>×{entry.weight}</b>
                      <button
                        type="button"
                        aria-label={`${entry.alias} 비율 올리기`}
                        onClick={() => setConfig((c) => setWeight(c, i, entry.weight + 1))}
                        disabled={!entry.included || entry.weight >= MAX_WEIGHT}
                      >
                        +
                      </button>
                    </span>
                  </li>
                ))}
              </ul>

              <div className="party-mode-row">
                {PARTY_MODES.map((m) => (
                  <button
                    key={m.key}
                    type="button"
                    className={`party-chip ${config.mode === m.key ? 'active' : ''}`}
                    aria-pressed={config.mode === m.key}
                    onClick={() => setConfig((c) => setMode(c, m.key))}
                  >
                    {m.key === 'last' ? '인원 뽑기' : m.ko}
                    <small>{m.hint}</small>
                  </button>
                ))}
              </div>

              {config.mode !== 'order' && (
                <div className="party-pick-row">
                  <span className="party-field-label">뽑을 인원</span>
                  <button
                    type="button"
                    aria-label="뽑을 인원 줄이기"
                    onClick={() => setConfig((c) => setPick(c, c.pick - 1))}
                    disabled={config.pick <= 1}
                  >
                    −
                  </button>
                  <b>{config.pick}명</b>
                  <button
                    type="button"
                    aria-label="뽑을 인원 늘리기"
                    onClick={() => setConfig((c) => setPick(c, c.pick + 1))}
                    disabled={config.pick >= Math.max(1, names.length - 1)}
                  >
                    +
                  </button>
                </div>
              )}
            </>
          )}

          <button
            type="button"
            className="party-primary"
            disabled={!canStart(config)}
            onClick={() => setPhase('branch')}
          >
            {canStart(config) ? '게임 고르기' : '2명 이상 입력하세요'}
          </button>
        </section>
      )}

      {isHost && phase === 'branch' && (
        <section className="party-branch" aria-label="게임 선정">
          <h2>게임 선택</h2>
          <div className="party-branch-row">
            <button
              type="button"
              className={`party-chip ${branch === 'pick' ? 'active' : ''}`}
              onClick={() => setBranch('pick')}
            >
              직접 선택<small>목록에서 게임 고르기</small>
            </button>
            <button
              type="button"
              className={`party-chip ${branch === 'random' ? 'active' : ''}`}
              onClick={() => setBranch('random')}
            >
              무작위<small>자동으로 진행되는 게임</small>
            </button>
            <button
              type="button"
              className={`party-chip ${branch === 'interactive' ? 'active' : ''}`}
              onClick={() => setBranch('interactive')}
            >
              참여형<small>함께 조작하는 게임</small>
            </button>
          </div>

          {branch === 'random' ? (
            <button
              type="button"
              className="party-primary"
              disabled={pool.length === 0}
              onClick={() => {
                const picked = randomFrom(pool);
                if (picked) beginRound(picked.slug);
                else setNotice('이용할 수 있는 게임이 없습니다.');
              }}
            >
              {pool.length ? `${pool.length}개 중 무작위로 시작하기` : '이용할 수 있는 게임이 없습니다'}
            </button>
          ) : (
            <>
              {branch === 'interactive' && (
                <div className="party-branch-row">
                  <button
                    type="button"
                    className="party-ghost"
                    disabled={pool.length === 0}
                    onClick={() => {
                      const picked = randomFrom(pool);
                      if (picked) beginRound(picked.slug);
                    }}
                  >
                    참여형 게임 무작위로 시작하기
                  </button>
                  {/* 익명 투표는 여기서만 뜬다 — 나머지 갈래는 방장이 정한다 */}
                  {votingApplies(branch, 'pick') && (
                    <button type="button" className="party-ghost" disabled={votePending || !room.connected || room.lost} onClick={beginVote}>
                      투표로 정하기
                    </button>
                  )}
                </div>
              )}
              <ul className="party-game-list">
                {pool.map((g) => (
                  <li key={g.slug}>
                    <button type="button" onClick={() => beginRound(g.slug)}>
                      <span>{g.title}</span>
                      {isInteractive(g) && <em>참여형</em>}
                    </button>
                  </li>
                ))}
                {pool.length === 0 && <li className="party-status">해당하는 게임이 없습니다.</li>}
              </ul>
            </>
          )}

          <button type="button" className="party-ghost" onClick={() => setPhase('setup')}>
            참가자 설정으로 돌아가기
          </button>
        </section>
      )}

      {isHost && phase === 'vote' && vote && (
        <section className="party-vote" aria-label="투표">
          <h2>게임 투표</h2>
          <VotePanel vote={vote} titles={titles} onCast={submitBallot} disabled={votePending || !room.connected || room.lost} />
        </section>
      )}
    </div>
  );
}

/**
 * 투표 판 — **중간 집계를 보여 주지 않는다.**
 * 서버가 마감 전에는 집계를 비워 보내므로 화면이 고를 것도 없다(뒤에 낸 사람이 흐름을 읽으면
 * 익명 투표가 아니게 된다). 보이는 것은 「몇 명이 냈는가」뿐이다.
 */
function VotePanel({
  vote,
  titles,
  onCast,
  disabled,
}: {
  vote: VoteView;
  titles: Record<string, string>;
  onCast: (slug: string) => void;
  disabled: boolean;
}) {
  return (
    <div className="party-vote-panel">
      {vote.open ? (
        <>
          <div className="party-name-grid">
            {vote.candidates.map((slug) => (
              <button key={slug} type="button" className="party-name-btn" disabled={disabled} onClick={() => onCast(slug)}>
                {titles[slug] ?? slug}
              </button>
            ))}
          </div>
          <p className="party-status">{vote.submitted}명이 투표했습니다. 모두 투표하면 마감됩니다.</p>
        </>
      ) : (
        <p className="party-result">
          결정: <strong>{titles[vote.winner ?? ''] ?? vote.winner}</strong>
        </p>
      )}
    </div>
  );
}
