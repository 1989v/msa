import type { GuideLang } from './regionLabel';
const copy: Record<string, [string,string]> = {
 "Show less":["紹介を折りたたむ","收起介绍"],
 "Read the full introduction":["紹介の全文を読む","阅读完整介绍"],
 "Loading the introduction…":["紹介を読み込み中…","正在加载介绍…"],
 "Explore the site on the map and discover its places below.":["地図で観光地を見て、下の一覧から場所ごとの解説をご覧ください。","在地图上探索景点，并从下方列表查看各地点解说。"],
 "Explore the buildings and paths on the map.":["地図で建物や道の配置をご覧ください。","在地图上查看建筑与道路分布。"],
"Audio guide": ["音声ガイド", "语音解说"], "Close audio guide": ["音声ガイドを閉じる", "关闭语音解说"], "Listen to audio guide": ["音声ガイドを聴く", "收听语音解说"], "Official Odii audio guide": ["オディ公式音声ガイド", "Odii 官方语音解说"], "Listen to the guide on Odii": ["オディで解説を聴く", "在 Odii 收听解说"], "Korea Tourism Organization · Listen on Odii": ["韓国観光公社 · オディで聴く", "韩国旅游发展局 · 在 Odii 收听"], "Read the official Odii transcript": ["オディの公式解説文を読む", "阅读 Odii 官方解说文字"], "Loading transcript…": ["解説文を読み込み中…", "正在加载解说文字…"], "A matching official transcript is not available.": ["この場所に対応する公式解説文はありません。", "暂无与此地点对应的官方解说文字。"], "Source: Korea Tourism Organization · Odii": ["出典：韓国観光公社 · オディ", "来源：韩国旅游发展局 · Odii"], "Loads the Korea Tourism Organization Odii player. Odii receives your IP, browser/device and story request, and may use cookies or browser storage. Location and autoplay are blocked.": ["押すと韓国観光公社のオディにIPアドレス、ブラウザー・端末情報、解説のリクエストが送信されます。オディはCookieやブラウザーの保存領域を利用する場合があります。位置情報と自動再生は無効です。", "点击后将向韩国旅游发展局 Odii 发送 IP 地址、浏览器与设备信息及解说请求。Odii 可能使用 Cookie 或浏览器存储。定位和自动播放已禁用。"]};
export function odiiCopy(text: string, lang: GuideLang): string {return lang === 'ja' ? copy[text]?.[0] ?? text : lang === 'zh-CN' ? copy[text]?.[1] ?? text : text;}
