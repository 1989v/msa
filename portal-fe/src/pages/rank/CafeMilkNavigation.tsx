import './CafeMilkNavigation.css';

/** Move within the mounted result set without changing the URL or private nearby state. */
export default function CafeMilkNavigation() {
  return <nav className="cafe-milk-navigation" aria-label="우유 음료 목록 이동">
    {[
      ['cafe-changeable-milk-heading', '우유 변경 음료'],
      ['cafe-native-milk-heading', '기본 대체유 음료'],
    ].map(([id, label]) => <a key={id} href={`#${id}`} onClick={event => {
      event.preventDefault();
      const target = document.getElementById(id);
      target?.focus({ preventScroll: true });
      target?.scrollIntoView({ block: 'start', behavior: 'auto' });
    }}>{label}</a>)}
  </nav>;
}
