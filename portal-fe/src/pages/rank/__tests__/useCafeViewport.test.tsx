import { useRef } from 'react';
import { render, fireEvent, screen } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import { useCafeViewport } from '../useCafeViewport';
function Cafe(){const ref=useRef<HTMLElement>(null);useCafeViewport(ref,'/cafe');return <main ref={ref}><div data-testid="surface">surface</div><button>first</button><button>second</button></main>;}
describe('cafe-scoped viewport behavior',()=>{
 it('restores the exact previous viewport on unmount and leaves other services alone',()=>{
  const meta=document.createElement('meta');meta.name='viewport';meta.content='width=device-width, initial-scale=1.0, viewport-fit=cover';document.head.append(meta);
  const view=render(<Cafe/>);expect(meta.content).toContain('maximum-scale=1');expect(meta.content).toContain('user-scalable=no');
  view.unmount();expect(meta.content).toBe('width=device-width, initial-scale=1.0, viewport-fit=cover');meta.remove();
 });
 it('guards supported pinch/double-tap gestures without losing rapid taps on different controls or single-finger scrolling',()=>{
  vi.spyOn(Date,'now').mockReturnValue(1000);
  const view=render(<Cafe/>);const surface=screen.getByTestId('surface');
  const pinch=new Event('gesturestart',{bubbles:true,cancelable:true});surface.dispatchEvent(pinch);expect(pinch.defaultPrevented).toBe(true);
  const tap=()=>{const e=new Event('touchend',{bubbles:true,cancelable:true});Object.defineProperty(e,'changedTouches',{value:[{}]});return e;};
  const first=tap();screen.getByText('first').dispatchEvent(first);
  const second=tap();screen.getByText('second').dispatchEvent(second);expect(first.defaultPrevented).toBe(false);expect(second.defaultPrevented).toBe(false);
  surface.dispatchEvent(tap());const doubled=tap();surface.dispatchEvent(doubled);expect(doubled.defaultPrevented).toBe(true);
  const scroll=new Event('touchstart',{bubbles:true,cancelable:true});Object.defineProperty(scroll,'touches',{value:[{}]});surface.dispatchEvent(scroll);expect(scroll.defaultPrevented).toBe(false);
  fireEvent.click(screen.getByText('first'));view.unmount();vi.restoreAllMocks();
 });
});
