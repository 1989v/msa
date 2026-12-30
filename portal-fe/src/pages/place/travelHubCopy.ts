import type {TravelLang} from './travel/paths';
export const travelHubCopy:Record<TravelLang,{title:string;schedule:string;stamps:string;records:string;nav:string;explore:string;emptyRecords:string}>={
 ko:{title:'내 여행',schedule:'일정',stamps:'방문 도장',records:'여행 기록',nav:'내 여행 메뉴',explore:'관광지 둘러보기',emptyRecords:'관광지 상세에서 여행 기록을 직접 켜면, 가까운 곳으로 확인된 장소 후보가 여기에 남습니다.'},
 en:{title:'My trip',schedule:'Itinerary',stamps:'Visit stamps',records:'Travel records',nav:'My travel sections',explore:'Explore attractions',emptyRecords:'Enable travel records on a place detail page to keep reviewed nearby candidates here.'},
 ja:{title:'マイトリップ',schedule:'旅程',stamps:'訪問スタンプ',records:'旅行記録',nav:'マイトラベルのメニュー',explore:'観光地を探す',emptyRecords:'スポット詳細で旅行記録を有効にすると、近くで確認した候補がここに残ります。'},
 'zh-CN':{title:'我的旅行',schedule:'行程',stamps:'到访印章',records:'旅行记录',nav:'我的旅行菜单',explore:'探索景点',emptyRecords:'在景点详情页主动开启旅行记录后，附近确认的候选地点会保存在这里。'},
};
export type TravelHubSection='schedule'|'stamps'|'records';
