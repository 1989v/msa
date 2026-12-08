import { useLocation } from 'react-router-dom';
import GNB from '../../components/GNB';
import { resolveExplorerHref } from '../../shell/serviceHref';

/** Desktop navigation for the ranking service family; mobile owns its original bars. */
export default function RankWebNav() {
  const { pathname } = useLocation();
  return <GNB showProfileLinks={false} pageLabel="랭킹" items={[
    { label: '랭킹 홈', href: resolveExplorerHref('rank', '/rank'), current: pathname === '/' || pathname === '/rank' },
    { label: '오늘 뭐하지?', to: '/events', current: pathname === '/events' },
    { label: '카페 음료 비교', to: '/cafe', current: pathname.startsWith('/cafe') },
    { label: '프롬프트 동료 리뷰', to: '/prompts', current: pathname.startsWith('/prompts') },
  ]} />;
}
