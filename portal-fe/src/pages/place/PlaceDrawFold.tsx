import { useState, type ComponentProps } from 'react';
import { ChevronDown } from 'lucide-react';
import PlaceDrawBoard from './PlaceDrawBoard';
import boardArt from '../../assets/art/home/pick-place.webp';

/**
 * 접어 둔 주사위 보드 — 목록 맨 위에 낮은 한 줄로 서고, 누르면 그 자리에 보드가 펼쳐진다.
 * 보드를 펼쳐 두면 목록의 첫 화면을 다 차지한다. 관광 허브에서만 쓴다(메인은 단추를 눌러 펼친 자리라 접지 않는다).
 */
export default function PlaceDrawFold(props: ComponentProps<typeof PlaceDrawBoard>) {
  const [open, setOpen] = useState(false);
  const ko = props.lang === 'ko';
  return (
    <div className="place-draw-fold" data-open={open}>
      <button
        type="button"
        className="place-draw-toggle"
        aria-expanded={open}
        aria-controls="place-draw-panel"
        onClick={() => setOpen((value) => !value)}
      >
        <img src={boardArt} alt="" width={636} height={354} decoding="async" />
        <span className="place-draw-toggle-text">
          <strong>{ko ? '주사위로 여행지 뽑기' : 'Roll the dice for a place'}</strong>
          <span>{ko ? '지역을 먼저 정하고 그 지역에서 한 곳을 뽑습니다' : 'Pick a region first, then one place there'}</span>
        </span>
        <ChevronDown className="place-draw-toggle-icon" size={20} aria-hidden="true" />
      </button>
      <div id="place-draw-panel" hidden={!open}>
        {open && <PlaceDrawBoard {...props} />}
      </div>
    </div>
  );
}
