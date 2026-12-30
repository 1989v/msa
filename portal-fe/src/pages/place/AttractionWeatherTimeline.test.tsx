import { cleanup, render as renderView, fireEvent, screen, within } from '@testing-library/react';
import { afterEach, describe, expect, it } from 'vitest';
import type { WeatherDay, WeatherOutlook } from '../../api/placeApi';
import AttractionWeather from './AttractionWeather';
const render = (...args: Parameters<typeof renderView>) => {
 const result = renderView(...args);
 const summary = result.container.querySelector('summary');
 if (summary) fireEvent.click(summary);
 return result;
};
const day = (date: string, extra: Partial<WeatherDay> = {}): WeatherDay => ({ date, source: 'SHORT', min: null, max: 0, am: { sky: '맑음', pop: 0 }, pm: null, allDay: null, ...extra });
const outlook = (days: WeatherDay[]): WeatherOutlook => ({ sigunguCode: '11110', shortBaseAt: '2026-12-31T05:00', midTmFc: '2026-12-31T06:00', days });
afterEach(cleanup);
describe('AttractionWeather supplied timeline', () => {
  it('sorts without mutation and rolls labels across the year on rerender', () => {
    const data = outlook([day('2027-01-02'), day('2026-12-31'), day('2027-01-01')]);
    const original = data.days.map(d => d.date);
    const { rerender } = render(<AttractionWeather outlook={data} today="2026-12-31" place="종로구" lang="ko" />);
    expect(screen.getAllByRole('listitem')[0]).toHaveTextContent('오늘');
    expect(screen.getAllByRole('listitem')[1]).toHaveTextContent('내일');
    rerender(<AttractionWeather outlook={data} today="2027-01-01" place="종로구" lang="ko" />);
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    expect(screen.getAllByRole('listitem')[0]).toHaveTextContent('오늘');
    expect(screen.getAllByRole('listitem')[1]).toHaveTextContent('내일');
    expect(data.days.map(d => d.date)).toEqual(original);
  });
  it('omits expired and invalid dates and retains the null contract', () => {
    const data = outlook([day('2026-12-30'), day('2027-02-30'), day('garbage')]);
    const { container, rerender } = render(<AttractionWeather outlook={data} today="2026-12-31" place="종로구" lang="ko" />);
    expect(container).toBeEmptyDOMElement();
    rerender(<AttractionWeather outlook={outlook([day('2027-01-01')])} today="invalid" place="종로구" lang="ko" />);
    expect(container).toBeEmptyDOMElement();
  });
  it('preserves zero, explains missing values and provides accessible dates and keyboard scrolling', () => {
    render(<AttractionWeather outlook={outlook([day('2026-12-31', { pm: { sky: '흐림', pop: null } })])} today="2026-12-31" place="종로구" lang="ko" />);
    const card = screen.getByRole('listitem');
    expect(card).toHaveTextContent('– / 0°');
    expect(within(card).getByLabelText('최저: 정보 없음')).toHaveTextContent('–');
    expect(within(card).getByLabelText('최고 0°')).toHaveTextContent('0°');
    expect(card).toHaveTextContent('오전: 맑음, 강수확률 0%');
    expect(card).toHaveTextContent('오후: 흐림, 강수확률 정보 없음');
    expect(screen.getByRole('list')).toHaveAttribute('tabindex', '0');
    expect(within(card).getByLabelText('2026-12-31 KST')).toHaveAttribute('datetime', '2026-12-31');
  });
  it('shows only valid issue times relevant to retained days with KST context', () => {
    const data = outlook([day('2026-12-30'), day('2027-01-01', { source: 'MID' })]);
    data.midTmFc = '2026-02-30T06:00';
    const { rerender } = render(<AttractionWeather outlook={data} today="2026-12-31" place="Jongno" lang="en" />);
    expect(screen.queryByText(/issued/)).not.toBeInTheDocument();
    expect(screen.getByText(/Dates and issue times/)).toHaveTextContent('KST');
    data.midTmFc = '2026-12-31T06:00';
    rerender(<AttractionWeather outlook={data} today="2026-12-31" place="Jongno" lang="en" />);
    expect(screen.getByText(/Source:/)).toHaveTextContent('Mid-range issued Dec 31, 06:00');
    expect(screen.getByText(/Source:/)).not.toHaveTextContent('Short-range issued');
    expect(screen.getByRole('listitem')).toHaveAttribute('data-weather-source', 'MID');
  });
  it('labels English all-day precipitation and missing periods', () => {
    render(<AttractionWeather outlook={outlook([day('2026-12-31', { allDay: { sky: '눈', pop: 0 }, am: null })])} today="2026-12-31" place="Jongno" lang="en" />);
    expect(screen.getByRole('listitem')).toHaveTextContent('All day: snow');
    expect(screen.getByRole('listitem')).toHaveTextContent('Chance of precipitation 0%');
  });
});

it('shows the forecast summary before opening the full timeline', () => {
 const { container } = renderView(<AttractionWeather outlook={outlook([day('2026-12-31')])} today="2026-12-31" place="종로구" lang="ko" />);
 expect(container.querySelector('details')).not.toHaveAttribute('open');
 expect(container.querySelector('.place-weather-brief')).toHaveTextContent('오늘');
 fireEvent.click(screen.getByText('날짜별 날씨 더 보기'));
 expect(container.querySelector('details')).toHaveAttribute('open');
});
