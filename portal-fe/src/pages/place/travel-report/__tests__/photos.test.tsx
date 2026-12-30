import {act,renderHook,waitFor,cleanup} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import {useLocalPhotos} from '../useLocalPhotos';
import {downsamplePhoto,disposePhoto} from '../localPhoto';
vi.mock('../localPhoto',()=>({PHOTO_COUNT_LIMIT:12,downsamplePhoto:vi.fn(),disposePhoto:vi.fn()}));
afterEach(()=>{cleanup();vi.clearAllMocks();});
it('retains kept photos and captions, prunes only removed keys and rejects late decodes',async()=>{
 const photo={url:'blob:a',width:1,height:1,blob:new Blob()};vi.mocked(downsamplePhoto).mockResolvedValue(photo);
 const {result}=renderHook(()=>useLocalPhotos());await act(()=>result.current.attach('a',new File([],'a')));act(()=>result.current.caption('a','kept'));act(()=>result.current.prune(new Set(['a','b'])));expect(result.current.photos.a).toBe(photo);expect(result.current.captions.a).toBe('kept');expect(disposePhoto).not.toHaveBeenCalledWith(photo);
 let resolve!:(value:typeof photo)=>void;vi.mocked(downsamplePhoto).mockImplementation(()=>new Promise(done=>{resolve=done;}));let pending!:Promise<void>;act(()=>{pending=result.current.attach('b',new File([],'b'));});act(()=>result.current.prune(new Set(['a'])));await act(async()=>{resolve({...photo,url:'blob:late'});await pending;});expect(result.current.photos.b).toBeUndefined();expect(disposePhoto).toHaveBeenCalledWith(expect.objectContaining({url:'blob:late'}));
 act(()=>result.current.prune(new Set()));await waitFor(()=>expect(result.current.photos).toEqual({}));expect(result.current.captions).toEqual({});
});
