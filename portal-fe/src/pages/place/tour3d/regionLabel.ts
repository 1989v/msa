export type GuideLang = 'ko' | 'en' | 'ja' | 'zh-CN';
const regions: Record<string, [string, string, string, string]> = {
 '11':['서울','Seoul','ソウル','首尔'], '26':['부산','Busan','釜山','釜山'], '27':['대구','Daegu','大邱','大邱'], '28':['인천','Incheon','仁川','仁川'], '29':['광주','Gwangju','光州','光州'], '30':['대전','Daejeon','大田','大田'], '31':['울산','Ulsan','蔚山','蔚山'], '36':['세종','Sejong','世宗','世宗'], '41':['경기','Gyeonggi','京畿道','京畿道'], '42':['강원','Gangwon','江原道','江原道'], '51':['강원','Gangwon','江原道','江原道'], '43':['충북','Chungcheongbuk-do','忠清北道','忠清北道'], '44':['충남','Chungcheongnam-do','忠清南道','忠清南道'], '45':['전북','Jeonbuk','全北','全北'], '52':['전북','Jeonbuk','全北','全北'], '46':['전남','Jeollanam-do','全羅南道','全罗南道'], '47':['경북','Gyeongsangbuk-do','慶尚北道','庆尚北道'], '48':['경남','Gyeongsangnam-do','慶尚南道','庆尚南道'], '50':['제주','Jeju','済州','济州']
};
export function regionLabel(sidoCode: string, lang: GuideLang): string { return regions[sidoCode]?.[(['ko','en','ja','zh-CN'] as const).indexOf(lang)] ?? sidoCode; }
