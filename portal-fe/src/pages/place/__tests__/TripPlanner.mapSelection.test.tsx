import {cleanup,fireEvent,render,screen,within} from '@testing-library/react';
import {afterEach,beforeEach,expect,it} from 'vitest';
import {TripPlanner} from '../TripPlanner';
import {TRIP_KEY} from '../tripPlan';
beforeEach(()=>{localStorage.clear();HTMLDialogElement.prototype.showModal=function(){this.setAttribute('open','');};HTMLDialogElement.prototype.close=function(){this.removeAttribute('open');};});
afterEach(cleanup);
it('links marker and row selection and preserves the selected occurrence while reordering a loop',()=>{
 const stops=[{id:'900001',name:'A',lang:'en',latitude:37,longitude:127},{id:'900002',name:'B',lang:'en',latitude:37.01,longitude:127.01},{id:'900001',name:'A',lang:'en',latitude:37,longitude:127}];
 localStorage.setItem(TRIP_KEY,JSON.stringify(stops));render(<TripPlanner lang="en"/>);fireEvent.click(screen.getByRole('button',{name:'My trip'}));
 const map=screen.getByRole('group',{name:/Numbered straight-line/});
 fireEvent.keyDown(within(map).getByRole('button',{name:'3. A'}),{key:'Enter'});
 expect(screen.getByRole('button',{name:'3. A · Select visit'})).toHaveAttribute('aria-pressed','true');
 fireEvent.keyDown(screen.getAllByRole('button',{name:'A reorder'})[1],{key:'ArrowUp'});
 expect(within(map).getByRole('button',{name:'2. A'})).toHaveAttribute('aria-pressed','true');
 expect(JSON.parse(localStorage.getItem(TRIP_KEY)!).map((row:{name:string})=>row.name)).toEqual(['A','A','B']);
 fireEvent.click(screen.getByRole('button',{name:'3. B · Select visit'}));expect(within(map).getByRole('button',{name:'3. B'})).toHaveAttribute('aria-pressed','true');
});
