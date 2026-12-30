import type { TripLanguage } from './tripPlan';
const copy: Record<string, [string, string]> = {
 "Select visit": ["訪問先を選択","选择到访地点"],
  "My trip": [
    "旅程",
    "我的行程"
  ],
  "Share language": [
    "共有する言語",
    "分享语言"
  ],
  "Share trip": [
    "旅程を共有",
    "分享行程"
  ],
  "Copy trip text": [
    "旅程をコピー",
    "复制行程"
  ],
  "Add course stops to my trip": [
    "コースを旅程に追加",
    "将路线加入行程"
  ],
  "Add to my trip": [
    "旅程に追加",
    "加入行程"
  ],
  "Close": [
    "閉じる",
    "关闭"
  ],
  "Undo": [
    "元に戻す",
    "撤销"
  ],
  "Last change undone.": [
    "前の変更を元に戻しました。",
    "已撤销上次更改。"
  ],
  "Straight line": [
    "直線距離",
    "直线距离"
  ],
  "Known legs only": [
    "位置情報のある区間のみ",
    "仅含已知位置的路段"
  ],
  "This course is already in your trip.": [
    "このコースは追加済みです。",
    "此路线已在行程中。"
  ],
  "Trip copied.": [
    "旅程をコピーしました。",
    "已复制行程。"
  ],
  "Could not copy. Select and copy the trip text below.": [
    "コピーできませんでした。下の旅程を選択してコピーしてください。",
    "无法复制，请选择下方行程文字进行复制。"
  ],
  "Trip shared.": [
    "旅程を共有しました。",
    "已分享行程。"
  ],
  "Sharing cancelled.": [
    "共有をキャンセルしました。",
    "已取消分享。"
  ],
  "This browser could not save your trip. Changes remain here until you leave.": [
    "旅程を保存できませんでした。この画面を離れると変更が失われる場合があります。",
    "无法保存行程，离开此页面后更改可能丢失。"
  ],
  "Where would you like to go?": [
    "どこに行きたいですか？",
    "想去哪里？"
  ],
  "Add places from their detail pages.": [
    "スポットの詳細ページから追加してください。",
    "请在景点详情页添加目的地。"
  ],
  "Drag the left handles to change visit order.": [
    "左のハンドルをドラッグして順番を変更できます。",
    "拖动左侧手柄调整游览顺序。"
  ],
  "Visit order": [
    "訪問順",
    "游览顺序"
  ],
  "reorder": [
    "順番を変更",
    "调整顺序"
  ],
  "Detail unavailable": [
    "詳細情報なし",
    "暂无详情"
  ],
  "From previous stop · straight line": [
    "前のスポットからの直線距離",
    "距上一站的直线距离"
  ],
  "More": [
    "その他",
    "更多"
  ],
  "edit": [
    "編集",
    "编辑"
  ],
  "move up": [
    "上へ移動",
    "上移"
  ],
  "Up": [
    "上へ",
    "上移"
  ],
  "move down": [
    "下へ移動",
    "下移"
  ],
  "Down": [
    "下へ",
    "下移"
  ],
  "remove": [
    "削除",
    "删除"
  ],
  "Remove": [
    "削除",
    "删除"
  ],
  "Route overview": [
    "ルート概要",
    "路线概览"
  ],
  "Use up and down arrow keys to reorder. Escape cancels dragging.": [
    "上下キーで順番を変更できます。Escapeでドラッグをキャンセルします。",
    "使用上下方向键调整顺序，Escape取消拖动。"
  ],
  "Known legs only: Unavailable because place coordinates are missing. ": [
    "位置情報がないため距離を計算できません。",
    "缺少位置信息，无法计算距离。"
  ],
  "Travel routes and times may differ.": [
    "実際の移動経路や所要時間とは異なります。",
    "实际路线和用时可能不同。"
  ],
  "Trip text to copy": [
    "コピーする旅程",
    "待复制的行程文字"
  ],
  "Numbered straight-line trip overview; missing locations break the line": [
    "番号付きの直線ルート。位置情報のない区間は表示しません。",
    "带编号的直线路线，缺少位置的路段不连线。"
  ],
  "Straight lines between known places": [
    "位置が分かるスポットを直線で結んでいます",
    "以直线连接位置已知的景点"
  ]
};
export function tripCopy(lang: TripLanguage, en: string, ko: string): string { return lang === 'ko' ? ko : lang === 'en' ? en : copy[en]?.[lang === 'ja' ? 0 : 1] ?? en; }
