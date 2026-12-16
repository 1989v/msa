import { useEffect } from 'react';

/** Legacy client navigation follows the same fixed destination as nginx. */
export default function SupportAdminRedirect() {
  useEffect(() => {
    const policy = document.createElement('meta');
    policy.name = 'referrer';
    policy.content = 'no-referrer';
    document.head.appendChild(policy);
    window.location.replace('https://admin.1989v.com/support');
    return () => policy.remove();
  }, []);
  return null;
}
