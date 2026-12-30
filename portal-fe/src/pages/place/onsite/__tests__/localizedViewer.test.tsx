import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import OnsitePanel from '../OnsitePanel';
import {representativeCenter} from '../../../../lib/placeCenters';
import {onsiteCopy} from '../copy';
vi.mock('../../tour3d/TourViewer',()=>({default:({site,lang,onClose}:{site:{id:string};lang:string;onClose:()=>void})=><section role="dialog" aria-label={`${lang} actual guide`}><span>{site.id}</span><span>{new URLSearchParams(window.location.search).get('point')}</span><button onClick={onClose}>Close actual guide</button></section>}));
afterEach(()=>{cleanup();window.history.replaceState(null,'','/');});
it.each(['ja','zh-CN'] as const)('mounts the existing viewer with selected point and closes on back in %s',async lang=>{
 window.history.replaceState(null,'',`/${lang}/attractions/palace`);const before=window.location.href;const center=representativeCenter({id:'1'})!;render(<OnsitePanel center={center} label="Palace" lang={lang} canRetry={false} retry={()=>{}} saved={false} onRecords={()=>{}}/>);fireEvent.click(screen.getByRole('button',{name:new RegExp(onsiteCopy[lang].first)}));const dialog=await screen.findByRole('dialog',{name:`${lang} actual guide`});expect(dialog).toHaveTextContent(center.siteId);expect(dialog).toHaveTextContent('way-170199440');fireEvent.click(screen.getByRole('button',{name:'Close actual guide'}));await waitFor(()=>expect(screen.queryByRole('dialog')).not.toBeInTheDocument());expect(window.location.href).toBe(before);
});
