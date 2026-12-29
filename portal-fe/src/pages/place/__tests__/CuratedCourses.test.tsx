import { beforeEach, expect, it } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import CuratedCourses from '../CuratedCourses';
import { TRIP_KEY } from '../tripPlan';
beforeEach(() => {
  localStorage.clear();
  HTMLDialogElement.prototype.showModal = function () { this.setAttribute('open', ''); };
});
it('finds Seoul and imports the published ordered stops once', () => {
  render(<CuratedCourses keyword="Seoul itinerary" />);
  const button = screen.getAllByRole('button', { name: 'Add course stops to my trip' })[0];
  fireEvent.click(button);
  const dialog = screen.getAllByRole('dialog')[0];
  expect(within(dialog).getAllByRole('listitem')).toHaveLength(3);
  fireEvent.click(button);
  expect(JSON.parse(localStorage.getItem(TRIP_KEY)!)).toHaveLength(3);
});
it('shows local names to domestic travelers', () => {
  render(<CuratedCourses lang="ko" />);
  expect(screen.getByText('태조 이성계, 조선을 건국하고 종묘와 사직을 세우다')).toBeTruthy();
  fireEvent.click(screen.getAllByText('방문지 보기')[0]);
  expect(screen.getByRole('link', { name: '사직공원' }).getAttribute('href')).toBe('/attractions/48');
});
it('finds related courses for a verified English place', () => {
  render(<CuratedCourses placeId="18304" />);
  expect(screen.getByText('Gimhae: traces of Gaya')).toBeTruthy();
  expect(screen.queryByText('Seoul: Sajik Park, palace and Jongmyo')).toBeNull();
});
