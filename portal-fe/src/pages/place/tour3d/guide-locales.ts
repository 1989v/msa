import titles from './point-titles.json';
import type { GuideLang } from './regionLabel';
export type LocalPoint = { title: string; description: string };
/** Original translations of our brief guide descriptions, not official Odii transcripts. */
const palace: Record<string, [LocalPoint, LocalPoint]> = {
 'way-170199440': [{title:'光化門',description:'景福宮の南側にある正門です。三つのアーチ形の入口の上に二層の楼閣があり、宮殿と都の大通りを結びます。'},{title:'光化门',description:'景福宫南面的正门。三座拱形门洞上建有两层楼阁，连接宫殿与都城的主要街道。'}],
 'way-170199428': [{title:'勤政殿',description:'朝鮮王朝の重要な国家儀式が行われた正殿です。名前には政治に励むという意味があり、王座の後ろには日月五峰図が置かれています。'},{title:'勤政殿',description:'景福宫举行重要国家仪式的正殿。殿名寓意勤于政事，王座后方陈设着日月五峰图。'}],
 'way-170199423': [{title:'思政殿',description:'王が臣下と国政を話し合った便殿です。名前には深く考えて正しい政治を行うという意味が込められています。'},{title:'思政殿',description:'国王与大臣商议国事的便殿。殿名寓意深思熟虑、施行善政。'}],
 'way-170199477': [{title:'康寧殿',description:'王が暮らし、眠った内殿です。康寧とは体が健やかで心が安らかな状態を意味します。'},{title:'康宁殿',description:'国王在内廷生活和就寝的殿阁。康宁意为身体健康、内心安宁。'}],
 'way-279961704': [{title:'交泰殿',description:'王妃が暮らした寝殿で、中宮殿とも呼ばれました。裏庭の峨嵋山につながり、屋根には高い棟を設けていません。'},{title:'交泰殿',description:'王妃生活的寝殿，也称中宫殿。后方连接峨眉山庭园，屋顶没有高起的正脊。'}],
 'way-842192001': [{title:'香遠亭',description:'香遠池の島に建つ、六角形の二層のあずまやです。北岸から島へ渡る酔香橋とともに、宮殿の裏庭を彩ります。'},{title:'香远亭',description:'建在香远池小岛上的六角形两层亭阁。醉香桥从北岸通向小岛，共同构成宫殿后苑的景色。'}]
};
const travelHighlights: Record<string, [LocalPoint, LocalPoint]> = {
  "way-116910966": [
    {
      "title": "慶基殿正殿",
      "description": "朝鮮王朝を開いた太祖・李成桂の肖像を祀る正殿です。"
    },
    {
      "title": "庆基殿正殿",
      "description": "这里供奉着朝鲜王朝开国君主太祖李成桂的御真。"
    }
  ],
  "way-425282023": [
    {
      "title": "御真博物館",
      "description": "王の肖像「御真」と、それを守り伝えてきた過程を学ぶ博物館です。"
    },
    {
      "title": "御真博物馆",
      "description": "通过王室肖像御真，了解这些画作如何被保存并流传至今。"
    }
  ],
  "way-382873000": [
    {
      "title": "梧木台",
      "description": "李成桂を記念する碑には、高宗の直筆による文字が刻まれています。"
    },
    {
      "title": "梧木台",
      "description": "纪念李成桂的碑文上，留有高宗亲笔题写的文字。"
    }
  ],
  "relation-10997588": [
    {
      "title": "月池",
      "description": "674年に造られた池です。三つの島と、東・北側の曲がりくねった岸辺に注目してください。"
    },
    {
      "title": "月池",
      "description": "这座池塘建于674年。可留意池中三座小岛，以及东侧和北侧曲折的岸线。"
    }
  ],
  "way-477417220": [
    {
      "title": "東宮と月池一帯",
      "description": "印は一棟の建物ではなく敷地を示します。池の西側では新羅王室が宴を開き、賓客を迎えました。"
    },
    {
      "title": "东宫与月池一带",
      "description": "标记指向整个区域，并非某一座殿阁。池塘西侧曾是新罗王室举行宴会、接待贵宾的地方。"
    }
  ],
  "node-368734307": [
    {
      "title": "河回世界仮面博物館",
      "description": "この地図は村の入口周辺です。博物館では河回別神クッ仮面劇の仮面と世界各地の仮面を紹介しています。"
    },
    {
      "title": "河回世界假面博物馆",
      "description": "地图展示村落入口周边。博物馆介绍河回别神祭假面舞的面具，以及世界各地的面具。"
    }
  ],
  "relation-11694000": [
    {
      "title": "洛東江と河回村",
      "description": "洛東江が大きく蛇行し、村の三方を囲みます。この入口周辺の地図に見えるのは、その一部です。"
    },
    {
      "title": "洛东江与河回村",
      "description": "洛东江蜿蜒环绕村落的三面。入口周边地图只展示河流的一部分，并未呈现完整河湾。"
    }
  ]
};
export function localizedPoint(id: string, lang: GuideLang): LocalPoint | undefined { return lang === 'ja' ? (travelHighlights[id] ?? palace[id])?.[0] : lang === 'zh-CN' ? (travelHighlights[id] ?? palace[id])?.[1] : undefined; }
export const languageFallback = {ja:'この場所の短い紹介文は英語または韓国語で表示しています。', 'zh-CN':'此地点的简短介绍现以英文或韩文显示。'};
export const officialFallback = {ja:'この場所に対応する日本語の公式音声・解説文はありません。', 'zh-CN':'此地点暂无对应的中文官方音频和解说文字。'};

// Manually reviewed title only; descriptions continue through the existing fallback.
// ja: https://jpn.khs.go.kr/public/html/HtmlPage.do?pageNo=2210000&pg=%2Fjpn%2F02%2Fpalace01_introduce.jsp&siteCd=JPN
// zh-CN: https://chinese.visitkorea.or.kr/svc/contents/contentsView.do?vcontsId=111262
const reviewedTitles: Record<string, Partial<Record<GuideLang,string>>> = {'way-1583598361': {ja:'興礼門','zh-CN':'兴礼门'}};
export function localizedPointTitle(id: string, lang: GuideLang): string | undefined { return reviewedTitles[id]?.[lang] ?? (titles as Record<string, Partial<Record<GuideLang, string>>>)[id]?.[lang] ?? localizedPoint(id, lang)?.title; }
