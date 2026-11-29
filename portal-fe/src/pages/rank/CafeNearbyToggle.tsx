export default function CafeNearbyToggle({ checked, onChange }: { checked: boolean; onChange: (checked: boolean) => void }) {
  return <button type="button" role="switch" aria-checked={checked} className="cafe-nearby-toggle" onClick={() => onChange(!checked)}><span aria-hidden="true" className="cafe-nearby-toggle__track"><span /></span>내 주변</button>;
}
