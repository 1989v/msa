import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { expect, it, vi } from 'vitest';
import { searchAttractions } from '../../../api/placeApi';
import { SIGHT_CATEGORIES } from '../../../seo/copy.mjs';
import BroaderSearch from './BroaderSearch';
vi.mock('../../../api/placeApi', () => ({searchAttractions:vi.fn().mockResolvedValue({attractions:[]})}));
it('uses the existing English catalogue only after an explicit search and passes named categories', async () => {
 render(<QueryClientProvider client={new QueryClient()}><BroaderSearch ja /></QueryClientProvider>);
 expect(searchAttractions).not.toHaveBeenCalled();
 fireEvent.change(screen.getByLabelText('英語の検索語'),{target:{value:'Seoul'}});
 fireEvent.click(screen.getByRole('button',{name:'英語のカタログで探す'}));
 await waitFor(() => expect(searchAttractions).toHaveBeenCalledWith({lang:'en',keyword:'Seoul',category:SIGHT_CATEGORIES.join(','),size:20}));
 expect(await screen.findByText('該当するスポットはありません。')).toBeInTheDocument();
});
