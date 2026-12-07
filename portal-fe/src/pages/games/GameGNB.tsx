import GNB from '../../components/GNB';

/** Public game pages share discovery; immersive play and the mobile drawer stay unchanged. */
export default function GameGNB({ lang }: { lang: 'ko' | 'en' }) {
  const prefix = lang === 'en' ? '/en' : '';
  const en = lang === 'en';
  return <GNB pageLabel={<span className="game-gnb-pill">GAME</span>} items={[]} desktopItems={[
    { label: en ? 'Browse games' : '게임 찾기', href: `${prefix}/games` },
    { label: en ? 'Decision games' : '랜덤 게임', href: `${prefix}/games/genre/decider` },
    { label: en ? 'My games' : '내 게임', href: `${prefix}/favorites` },
    { label: en ? 'History' : '기록', href: `${prefix}/history` },
  ]} />;
}
