import GNB from '../../components/GNB';

/** Public game pages share discovery; immersive play and the mobile drawer stay unchanged. */
export default function GameGNB({ lang }: { lang: 'ko' | 'en' }) {
  const prefix = lang === 'en' ? '/en' : '';
  return <GNB items={[]} desktopItems={[
    { label: lang === 'en' ? 'Browse games' : '게임 둘러보기', href: `${prefix}/games` },
    { label: lang === 'en' ? 'My favorites' : '내 찜', href: `${prefix}/favorites` },
  ]} />;
}
