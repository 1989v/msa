import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { SIGHT_CATEGORIES } from '../../../seo/copy.mjs';
import { searchAttractions } from '../../../api/placeApi';
export default function BroaderSearch({ ja }: { ja: boolean }) {
  const [query, setQuery] = useState('');
  const results = useQuery({ queryKey: ['travel-broader', query], queryFn: () => searchAttractions({lang:'en', keyword:query, category:SIGHT_CATEGORIES.join(','),size:20}), enabled:!!query, retry:1 });
  return <section><form onSubmit={event => {event.preventDefault();setQuery(String(new FormData(event.currentTarget).get('keyword') ?? '').trim());}}><label htmlFor="travel-english">{ja ? '英語の検索語' : '英语关键词'}</label><input id="travel-english" name="keyword" type="search" required /><button>{ja ? '英語のカタログで探す' : '搜索英语目录'}</button></form>{results.isFetching && <p role="status">{ja ? '検索中…' : '搜索中…'}</p>}{results.isError && <p role="alert">{ja ? '検索できませんでした。もう一度お試しください。' : '搜索失败，请重试。'} <button onClick={() => void results.refetch()}>{ja ? '再試行' : '重试'}</button></p>}{results.data && <><p>{ja ? '結果は英語です（最大20件）。' : '结果以英语显示（最多20条）。'}</p><ul lang="en">{results.data.attractions.map(place => <li key={place.id}><a href={`/en/attractions/${place.id}`}>{place.title}</a></li>)}</ul>{!results.data.attractions.length && <p>{ja ? '該当するスポットはありません。' : '没有找到匹配的景点。'}</p>}</>}</section>;
}
