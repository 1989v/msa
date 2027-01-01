import GNB from '../components/GNB';
import Footer from '../components/Footer';
import { portalTitle, portalUrl } from '../seo/copy.mjs';
import { useSeo } from '../seo/useSeo';
import { useHeritageSurface } from '../hooks/useHeritageSurface';
import { useReveal } from '../hooks/useReveal';
import './PrivacyPage.css';

/** 개정일 — 본문을 고치면 반드시 함께 올린다. 방침은 '언제부터의 약속인지'가 내용의 일부다. */
const EFFECTIVE_DATE = '2027-01-01';
const CONTACT_EMAIL = '1989v@naver.com';

/**
 * 개인정보처리방침.
 *
 * 광고를 붙이려면 있어야 하는 문서다(ADR-0076). 다만 심사 통과가 목적인 형식 문서가
 * 아니라 **실제로 무엇을 받는지**를 적는다 — GA·AdSense·지도는 각각 다른 것을 가져가고,
 * 이력서 호스트는 광고도 분석도 싣지 않는다는 것이 이 사이트의 실제 동작이다.
 *
 * 본문을 마크다운으로 두지 않는 이유: 원본이 DB 도 어드민도 아니라 이 파일 하나뿐인데
 * 파서를 끼우면 렌더 경로만 길어진다. 대신 개정일을 상수로 올려 갱신을 강제한다.
 *
 * 모든 호스트에서 같은 주소(apex `/privacy`)를 가리킨다. 호스트마다 방침을 따로 두면
 * 한 곳만 고쳐진 채로 남는다.
 */
export default function PrivacyPage() {
  useHeritageSurface();
  const reveal = useReveal();
  useSeo({
    title: portalTitle('개인정보처리방침'),
    description:
      '1989v.com 과 하위 서비스가 수집하는 정보, 사용하는 쿠키와 제3자 도구, 보관 기간과 이용자의 선택권을 정리한 문서입니다.',
    canonical: portalUrl('/privacy'),
  });

  return (
    <>
      <GNB items={[{ label: '홈', href: '/' }]} />
      <div className="privacy-page">
        <div className="privacy-inner">
          <header className="privacy-header kh-stagger" ref={reveal}>
            <span className="kh-section-label kh-seep">Privacy</span>
            <h1 className="privacy-title kh-seep">개인정보처리방침</h1>
            <p className="privacy-effective kh-mono kh-seep">시행일 {EFFECTIVE_DATE}</p>
          </header>

          <article className="privacy-body">
            <section className="privacy-section">
              <h2>1. 이 방침이 적용되는 범위</h2>
              <p>
                이 방침은 <strong>1989v.com</strong>과 그 하위 서비스에 적용됩니다 —
                게임(game), 관광지 검색(place), 블로그(blog), 혜택 링크(deal), 스토어(/shop),
                개념 사전(/tech).
              </p>
              <p>
                이력서 호스트(resume)는 <strong>예외</strong>입니다. 열람 자체가 제한된 문서라
                광고도 분석 도구도 싣지 않으며, 아래 4항의 제3자 도구가 그 화면에서는
                동작하지 않습니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>2. 수집하는 정보</h2>
              <p>
                <strong>
                  IP 주소와 브라우저 정보 원문은 데이터베이스에 저장하지 않습니다.
                </strong>{' '}
                방문자 구분에는 브라우저에 저장되는 <em>무작위 번호</em>만 씁니다. 이 번호는
                누구인지 알려주지 않으며, 브라우저에서 쿠키와 저장소를 지우면 그 즉시 이전
                기록과의 연결이 끊깁니다.
              </p>
              <table className="kh-table privacy-table">
                <thead>
                  <tr>
                    <th>언제</th>
                    <th>무엇</th>
                    <th>왜</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>모든 방문</td>
                    <td>무작위 방문자 번호(쿠키)</td>
                    <td>같은 사람의 중복 조회를 한 번으로 세기 위해</td>
                  </tr>
                  <tr>
                    <td>글·게임·관광지 조회</td>
                    <td>무엇을 어느 날 봤는지 + 방문자 번호</td>
                    <td>조회수 집계</td>
                  </tr>
                  <tr>
                    <td>게임·관광지의 공개 화면을 처음 열 때</td>
                    <td>화면 성능 지표(LCP·INP·CLS), 평가, 화면 종류와 언어를 Google Analytics로 전송합니다. 이 성능 이벤트에는 상세 주소·검색어·초대 코드·요소 정보·별도 이용자 번호를 넣지 않습니다.</td>
                    <td>처음 연 문서의 로딩·반응·화면 안정성을 측정해 개선하기 위해. 앱 안 화면 이동이나 게임 프레임 내부의 성능 지표는 아닙니다.</td>
                  </tr>
                  <tr>
                    <td>통합 검색 · 관광지 검색</td>
                    <td>
                      검색어와 고른 조건(지역·분류·속성·반경) + 방문자 번호. 기기 위치 좌표는 저장하지
                      않습니다. 90일 보관(6항의 조회 · 클릭 기록과 같은 기간)
                    </td>
                    <td>결과가 없거나 부족한 검색을 찾아 검색 품질을 고치기 위해</td>
                  </tr>
                  <tr>
                    <td>place 방문을 시작할 때(탭마다 한 번)</td>
                    <td>
                      직전 사이트의 도메인(주소 전체 아님) · 캠페인 표시(utm) · 처음 연 화면 종류 +
                      방문자 번호. 90일 보관(6항의 조회 · 클릭 기록과 같은 기간)
                    </td>
                    <td>검색·외부 링크로 들어온 방문을 세어 사이트를 알리는 작업의 효과를 보기 위해</td>
                  </tr>
                  <tr>
                    <td>3D 관광 안내에서 내 위치 확인을 누를 때</td>
                    <td>권한을 허용한 경우 브라우저에서 좌표와 정확도를 사용합니다. 이 안내 화면은 좌표를 저장하거나 서버로 보내지 않습니다.</td>
                    <td>지도에 내 위치를 표시하고 거리와 주변 해설을 계산합니다. 브라우저나 기기의 위치 서비스는 자체 제공업체에 접속할 수 있습니다.</td>
                  </tr>
                  <tr>
                    <td>관광지 상세에서 ‘여행 기록’을 직접 켤 때</td>
                    <td>기기 위치와 정확도를 잠시 확인합니다. 기기 좌표는 저장·전송하지 않고, 가까운 곳으로 확인된 관광지의 공개 식별자·표시 이름·공개 좌표·확인 시각만 이 기기의 브라우저 저장소에 남깁니다.</td>
                    <td>이용자가 나중에 검토할 장소 후보를 남기기 위해. 실제 방문이나 체류 시간을 확인한 기록은 아닙니다.</td>
                  </tr>
                  <tr>
                    <td>카페 주변 매장 찾기에서 ‘현재 위치 사용’을 누를 때</td>
                    <td>권한을 허용한 경우 기기 위치 좌표를 한 번 읽어 주변 매장을 찾는 요청에 담아 서버로 보냅니다. 서버는 좌표를 저장하거나 기록에 남기지 않고, 이 요청에는 방문자 번호를 붙이지 않습니다. 화면을 벗어나면 브라우저에서도 지웁니다.</td>
                    <td>가까운 매장을 거리순으로 보여 주기 위해. 지역을 직접 고르면 기기 위치를 쓰지 않습니다.</td>
                  </tr>
                  <tr>
                    <td>카페 음료 비교에서 화면을 누르거나 키를 누른 뒤</td>
                    <td>
                      연 화면의 종류, 상세에서 연 음료와 브랜드 목록의 브랜드(공개 식별자), 검색했을 때의 결과
                      개수, 비교 담기·찜을 눌렀다는 사실 + 방문자 번호. 검색어, 위치와 고른 지역, 어떤 음료를 담거나
                      찜했는지는 남기지 않습니다. 입력 없이 열기만 한 방문은 남기지 않습니다. 90일 보관(6항의 조회 ·
                      클릭 기록과 같은 기간)
                    </td>
                    <td>어떤 화면과 음료가 실제로 쓰이는지 보고 화면을 고치기 위해</td>
                  </tr>
                  <tr>
                    <td>혜택 링크 클릭</td>
                    <td>어떤 링크를 언제, 들어온 사이트 주소, 브라우저 종류(예: Chrome)</td>
                    <td>어떤 혜택이 실제로 쓰이는지 파악</td>
                  </tr>
                  <tr>
                    <td>단축 주소 클릭</td>
                    <td>
                      어떤 글·게임·관광지를 언제, 들어온 사이트 주소, 브라우저 종류(예: Chrome).
                      이력서 단축 주소는 언제 열렸는지만
                    </td>
                    <td>공유한 주소가 실제로 쓰이는지 파악</td>
                  </tr>
                  <tr>
                    <td>소셜 로그인</td>
                    <td>제공자 구분(Google·Kakao)과 계정 식별번호를 가린 값</td>
                    <td>다음 로그인 때 같은 회원임을 알아보기 위해</td>
                  </tr>
                  <tr>
                    <td>찜 · 평점 · 좋아요</td>
                    <td>대상 식별자와 시각</td>
                    <td>다시 볼 때 목록을 복원</td>
                  </tr>
                  <tr>
                    <td>블로그 댓글</td>
                    <td>작성 내용, 표시 이름, 작성 시각</td>
                    <td>댓글 표시</td>
                  </tr>
                  <tr>
                    <td>스토어 주문</td>
                    <td>주문 내역(데모 데이터)</td>
                    <td>주문 흐름 시연</td>
                  </tr>
                  <tr>
                    <td>스토어 입점 신청(판매자)</td>
                    <td>
                      판매자 정보 — 상호, 사업자등록번호, 대표자명, 정산 은행·계좌번호, 배송비,
                      정산 주기
                    </td>
                    <td>입점 심사와 판매 대금 정산</td>
                  </tr>
                </tbody>
              </table>
              <p>
                IP 주소는 <strong>저장하지 않고</strong>, 짧은 시간 동안 과도한 요청을 막는
                용도로만 사용한 뒤 자동으로 사라집니다. 서버 접속 로그는 별도 저장소에
                적재하지 않으며 컨테이너가 교체되면 함께 사라집니다. 검색엔진·AI 수집 로봇의
                요청은 로봇 종류 · 페이지 종류 · 응답 코드별 <strong>시간당 건수로만</strong>{' '}
                남기며, IP · 주소 · 브라우저 정보는 남기지 않습니다.
              </p>
              <p>
                <strong>소셜 로그인에서도 이메일과 실명을 받지 않습니다.</strong> 로그인 시
                요청하는 권한은 &lsquo;로그인&rsquo; 하나뿐이라 이메일·이름은 저희에게
                전달되지 않습니다. 계정 식별번호도 그대로 두지 않고 <em>되돌릴 수 없는 형태로
                바꿔서</em> 보관하므로, 저장된 값만으로는 어느 소셜 계정인지 알 수 없습니다.
                화면에 보이는 이름은 가입할 때 저희가 만들어 드리는 것이고 언제든 바꿀 수
                있습니다.
              </p>
              <p>
                <strong>판매자의 정산 계좌번호는 암호화해 저장합니다.</strong> 화면과 관리
                도구에는 끝 4자리만 보이고, 원래 번호는 판매 대금을 보낼 때만 풀어 씁니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>3. 쿠키</h2>
              <p>내 여행 일정은 이 브라우저의 localStorage에 장소 이름, 공개 관광지 식별자, 언어, 공개 장소 좌표와 방문 순서를 저장합니다. 브라우저 저장소를 지우면 삭제됩니다. 저장하지 못한 변경 내용은 화면에 잠시 남을 수 있습니다. ‘여행 일정 공유’를 누르면 공개 장소 식별자, 언어와 방문 순서만 담은 링크를 보냅니다. 받는 사람은 공개 장소 정보를 불러와 확인한 뒤 자신의 일정에 추가할 수 있습니다. 상세 링크가 없는 장소가 있거나 ‘여행 일정 복사’를 누르면 장소 이름과 공개 상세 링크를 텍스트로 보냅니다. 상세 링크가 없는 장소는 이름만 보냅니다. 현재 GPS 위치, 저장된 장소 좌표, 프로필, 세션과 추적 식별자는 공유 내용에 넣지 않습니다. 운영체제 공유창에서 설치된 앱을 직접 선택할 수 있습니다.</p>
              <p lang="en">My trip stores place names, public attraction IDs, languages, public place coordinates and visit order in this browser’s localStorage. Clearing browser storage removes it. Unsaved changes may remain temporarily on screen. Share trip sends a link containing only public place IDs, languages and visit order. Recipients can load public place details and explicitly append them to their trip. Copy trip text, or sharing a trip with unlinked stops, sends ordered names and public place.1989v.com attraction links as text. Stops without detail links include only their names. Shared text excludes current GPS location, saved coordinates, profiles, sessions and tracking identifiers. You choose an installed app in the system share sheet.</p>
              <h3>방문 도장(수동 기록)</h3>
              <p>
                방문 도장은 이용자가 직접 남기는 기록입니다. 공개 관광지 식별자, 표시 이름,
                언어와 도장을 찍은 시각을 이 기기의 localStorage에 저장합니다. 여행 기록의
                위치 확인 후보와 별도로 보관하며, 7일 정리를 적용하지 않습니다. ‘내 여행’의
                ‘방문 도장’에서 삭제할 수 있고, 보고서에는 이용자가 직접 포함한 도장만 사용합니다.
                도장을 찍은 시각은 실제 방문 시각이나 체류 시간을 확인한 값이 아닙니다.
              </p>
              <h3>여행 기록(선택 기능)</h3>
              <p>
                여행 기록은 기본으로 꺼져 있습니다. 직접 켜면 같은 탭에서 최대 4시간 동안 유지되며,
                동의 만료 시각만 sessionStorage에 저장합니다. 관광지 상세가 화면에 보이는 동안
                장소마다 위치를 한 번 확인하고, 다음 장소부터는 위치 권한이 이미 허용된 경우에만
                확인합니다. 화면을 숨기거나 떠나면 진행 중인 확인 결과를 기록하지 않으며,
                백그라운드에서 이동을 계속 추적하지 않습니다. 확인에 실패하면 현장 모드에서 이미 허용된 권한으로 한 번 더 확인할 수 있으며 동의 만료 시각은 늘어나지 않습니다. 브라우저나 기기의 위치 서비스는
                자체 제공업체에 접속할 수 있습니다.
              </p>
              <p>
                확인된 관광지의 공개 식별자, 표시 이름, 공개 좌표와 확인 시각만 localStorage에
                저장합니다. 실제 기기 좌표와 정확도는 보관하거나 서버로 보내지 않습니다.
                위치가 오래되었거나 오차가 크거나 가까운 곳으로 확인되지 않으면 기록하지 않습니다.
                이 기록은 방문 여부나 체류 시간을 확정하지 않으며, 분석 이벤트나 여행 일정 공유
                링크에 넣지 않습니다. 같은 기기를 쓰는 사람이 기록을 볼 수 있습니다.
              </p>
              <p>
                ‘내 여행’의 ‘여행 기록’에서 날짜별로 기록을 검토하고 내보낼 항목을 선택할 수 있습니다.
                저장한 Markdown 파일에는 선택한 장소 이름, 공개 정보에서 확인한 시·도,
                한국 시간 기준 확인 시각과 공개 장소의 지도 링크가 들어갑니다.
                보고서는 선택한 공개 위치의 지도 개요와 날짜별 목록으로 미리 볼 수 있으며,
                브라우저에서 인쇄·PDF로 저장하거나 PNG 파일로 저장할 수 있습니다.
                사진과 메모는 직접 첨부한 경우에만 보고서에 넣습니다. 사진은 JPEG·PNG·WebP만
                받고, 원본 메타데이터를 담지 않도록 축소해 이 화면에서만 임시로 사용합니다.
                사진과 메모를 서버에 올리거나 브라우저 저장소에 보관하지 않으며, 해당 항목의 선택을 해제하거나
                여행 기록 탭·편집 화면을 닫으면 지웁니다. 인쇄·PDF·PNG에는 선택한 축소 사진과
                메모가 들어갈 수 있고, Markdown에는 사진 대신 메모만 넣습니다.
                내려받은 파일은 별도 사본이므로 브라우저에서 기록을 지우거나 보관 기간이 지나도
                자동 삭제되지 않습니다. 파일은 이용자가 따로 삭제해야 합니다.
              </p>
              <p>쿠키는 세 가지 목적으로만 씁니다.</p>
              <ul>
                <li>
                  <strong>기능</strong> — 로그인 상태 유지, 밝은 화면/어두운 화면 선택 기억.
                </li>
                <li>
                  <strong>분석</strong> — 방문자 수와 유입 경로 집계(Google Analytics).
                </li>
                <li>
                  <strong>광고</strong> — 광고 게재와 중복 노출 방지(Google AdSense).
                </li>
              </ul>
              <p>
                브라우저 설정에서 쿠키를 차단할 수 있습니다. 기능 쿠키까지 막으면 로그인이
                유지되지 않습니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>4. 제3자 도구</h2>
              <p>
                아래 도구는 각 사업자가 직접 정보를 수집하며, 그 처리는 해당 사업자의 방침을
                따릅니다.
              </p>
              <table className="kh-table privacy-table">
                <thead>
                  <tr>
                    <th>도구</th>
                    <th>쓰는 곳</th>
                    <th>방침</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Google Analytics</td>
                    <td>이력서 호스트를 제외한 전 화면</td>
                    <td>
                      <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">
                        policies.google.com/privacy
                      </a>
                    </td>
                  </tr>
                  <tr>
                    <td>Google AdSense</td>
                    <td>이력서 호스트를 제외한 전 화면</td>
                    <td>
                      <a
                        href="https://policies.google.com/technologies/ads"
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        policies.google.com/technologies/ads
                      </a>
                    </td>
                  </tr>
                  <tr>
                    <td>네이버 지도(네이버클라우드)</td>
                    <td>관광지 · 주변 탐색 · 카페 매장 지도(‘지도 보기’를 누르고 지도 이용 확인을 통과하면 불러옴)</td>
                    <td>
                      <a href="https://www.ncloud.com/policy/infou" target="_blank" rel="noopener noreferrer">
                        네이버클라우드 개인정보처리방침
                      </a>
                    </td>
                  </tr>
                  <tr>
                    <td>Cloudflare Turnstile</td>
                    <td>관광지 · 주변 탐색 · 카페 매장 지도(‘지도 보기’를 누른 뒤 자동 접속인지 확인하며, 전통시장 전용 지도에는 사용하지 않음)</td>
                    <td>
                      <a href="https://www.cloudflare.com/turnstile-privacy-policy/" target="_blank" rel="noopener noreferrer">
                        Cloudflare Turnstile 개인정보 안내
                      </a>
                    </td>
                  </tr>
                  <tr>
                    <td>한국관광공사 오디</td>
                    <td>3D 관광 안내에서 ‘음성 해설 듣기’를 누를 때 공식 플레이어를 불러옵니다. 오디에 IP 주소, 브라우저·기기 정보와 요청한 해설 정보가 전달되며, 오디가 쿠키나 브라우저 저장소를 사용할 수 있습니다. 플레이어에 위치 권한과 자동 재생 권한은 부여하지 않습니다. 닫으면 플레이어 연결을 해제합니다. 오디 링크로 이동할 때도 오디에 접속합니다.</td>
                    <td><a href="https://www.odii.kr/" target="_blank" rel="noopener noreferrer">오디 공식 사이트</a></td>
                  </tr>
                  <tr>
                    <td>OpenFreeMap</td>
                    <td>전통시장 전용 지도에 사용합니다. 관광지 · 주변 탐색 · 카페 매장 지도에서는 이용자가 지도를 요청한 뒤 네이버 지도를 쓸 수 없을 때 대신 불러옵니다.</td>
                    <td>
                      <a href="https://openfreemap.org/privacy/" target="_blank" rel="noopener noreferrer">
                        OpenFreeMap 개인정보처리방침
                      </a>
                    </td>
                  </tr>
                </tbody>
              </table>
              <p>
                Google 을 포함한 제3자 공급업체는 쿠키를 사용해 이 사이트나 다른 사이트의 방문
                기록을 바탕으로 광고를 게재합니다. 맞춤 광고는{' '}
                <a
                  href="https://www.google.com/settings/ads"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Google 광고 설정
                </a>
                에서 끌 수 있고, 참여 업체 전반은{' '}
                <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener noreferrer">
                  aboutads.info
                </a>
                에서 한 번에 거부할 수 있습니다. 분석 수집만 막으려면{' '}
                <a
                  href="https://tools.google.com/dlpage/gaoptout"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  Google Analytics 차단 부가기능
                </a>
                을 설치하면 됩니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>5. 외부로 나가는 링크</h2>
              <p>
                여행 기록의 ‘Google 지도 링크 보기’는 선택한 관광지의 공개 좌표로 만든
                링크 텍스트를 보여 줍니다. 이 사이트는 링크 보기·복사·파일 저장만으로
                Google에 접속하지 않습니다. 생성된 Google 지도 링크를 직접 열면 선택한
                공개 장소 좌표가 Google에 전달됩니다. 링크에는 실제 기기 좌표나 확인 시각을
                넣지 않으며, 실제 이동 이력이 아닌 공개 장소 사이의 경로를 Google이 계산합니다.
              </p>
              <p>
                혜택 링크(deal) 화면의 일부 링크는 제휴 링크이며, 이동한 곳에서 구매가
                일어나면 수수료를 받습니다. 해당 링크에는 그 사실이 링크 옆에 표시됩니다.
                링크를 눌러 다른 사이트로 이동한 뒤의 개인정보 처리는 그 사이트의 방침을
                따릅니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>6. 보관과 파기</h2>
              <ul>
                <li>
                  <strong>여행 기록</strong> — 이 기기에 최대 <strong>200건</strong>을 보관하며,
                  확인 시각부터 <strong>7일</strong> 지난 기록은 다음 조회 때 정리합니다.
                  브라우저가 닫혀 있는 동안 정확히 7일 후에 삭제되는 것은 아닙니다.
                  개별 삭제와 전체 삭제는 즉시 적용됩니다. ‘여행 기록 중지’를 누르면 동의
                  만료 설정을 지우고 이후 기록을 멈춥니다. 중지·삭제 뒤 늦게 도착한 위치 응답도
                  저장하지 않습니다. 이미 남은 기록은 중지만으로 지워지지 않으므로 따로 삭제할 수
                  있습니다. 브라우저 저장소를 지워도 삭제됩니다.
                </li>
                <li>
                  <strong>회원 정보</strong> — 탈퇴 시 지체 없이 파기합니다.
                </li>
                <li>
                  <strong>댓글 · 찜 · 평점</strong> — 탈퇴 또는 삭제 요청 시 파기합니다.
                </li>
                <li>
                  <strong>방문자 번호</strong> — 쿠키 유효기간은 발급일로부터 1년입니다.
                  브라우저에서 지우면 그 즉시 사라집니다.
                </li>
                <li>
                  <strong>조회 · 클릭 기록</strong> — <strong>90일</strong> 보관 후
                  자동으로 삭제합니다. 화면 행동 기록(노출 · 클릭 · 검색)은 저장소의 보관기간 설정이, 그 밖의
                  조회 · 클릭 기록은 매주 도는 정리 작업이 기간이 지난 기록을 지웁니다.
                </li>
                <li>
                  <strong>광고 빈도 제한용 방문자 식별자</strong> — 같은 광고가 한 사람에게 너무 자주
                  나가지 않도록 방문자 번호를 해시로 바꿔 <strong>최대 25시간</strong> 보관하고, 그
                  뒤 자동으로 사라집니다. 광고 노출·클릭 이벤트 원장은 <strong>90일</strong> 보관 후
                  자동으로 삭제합니다. 자체 광고는 보고 있는 화면의 주제로만 고르며, 방문 기록으로
                  관심사를 추정하는 <strong>행태 타기팅은 하지 않습니다</strong>.
                </li>
                <li>
                  <strong>랭킹 관리자 교정 감사</strong> — 관리자 회원 ID, 변경 전후 값·근거와 사유를
                  <strong>1년</strong> 보관한 뒤 자동 파기합니다. 운영 책임 추적을 위해 회원 탈퇴 뒤에도
                  이 기간까지 유지하며, 이름·이메일은 복제하지 않습니다.
                </li>
                <li>
                  <strong>이력서 열람 기록</strong> — <strong>1년</strong> 보관 후 자동으로
                  삭제합니다. 어떤 공유 링크가 언제 열렸는지만 남고, 열람한 사람을 식별하는
                  정보는 기록하지 않습니다.
                </li>
                <li>
                  <strong>단축 주소 클릭 기록</strong> — 글·게임·관광지 단축 주소는{' '}
                  <strong>90일</strong>, 이력서 단축 주소는 <strong>1년</strong> 보관 후 매주
                  도는 정리 작업이 자동으로 삭제합니다. 링크 미리보기를 만드는 봇의 접속은
                  기록하지 않습니다.
                </li>
                <li>
                  <strong>친구 그룹(별칭)</strong> — 게임에서 여럿이 모일 때 쓰는 참가자 명부입니다.
                  <strong>계정 저장을 켠 경우에만</strong> 서버에 보관하며, 끄면 그 즉시 파기합니다.
                  탈퇴할 때도 함께 파기합니다. 켜 둔 경우 <strong>마지막으로 사용한 날부터 1년</strong>
                  동안 쓰지 않으면 매주 도는 정리 작업이 자동으로 지웁니다. 별칭은 이용자가 직접
                  적는 값이라 실명이 들어올 수 있으므로 개인정보로 취급하며, 화면에서 별명 사용을
                  권합니다. 계정 저장을 켜지 않으면 명부는 기기에만 남고 서버로 보내지 않습니다.
                </li>
                <li>
                  <strong>판매자 정보</strong> — 입점 신청이 반려되면{' '}
                  <strong>반려일로부터 30일</strong> 뒤 매일 도는 정리 작업이
                  상호·사업자등록번호·대표자명·정산 계좌를 지웁니다. 신청 번호·상태·반려 사유와 그 시각만 남깁니다.
                  승인된 판매자의 정보는 정산이 이어지는 동안 보관합니다.
                </li>
                <li>
                  <strong>정산 기록</strong> — 판매 대금 정산 내역은 전자상거래법에 따라{' '}
                  <strong>5년</strong> 보관합니다.
                </li>
                <li>
                  법령이 보관을 요구하는 기록은 그 기간을 따릅니다(전자상거래법의 계약·결제
                  기록 5년 등).
                </li>
              </ul>
            </section>

            <section className="privacy-section">
              <h2>7. 이용자의 권리</h2>
              <p>
                본인의 정보에 대해 <strong>열람·정정·삭제·처리 정지</strong>를 요구할 수
                있습니다. 아래 연락처로 요청하시면 확인 후 처리하고 결과를 알려드립니다.
                만 14세 미만 아동의 정보는 수집하지 않습니다.
              </p>
            </section>

            <section className="privacy-section">
              <h2>8. 문의</h2>
              <p>
                개인정보 보호책임자 — 권기덕 ·{' '}
                <a href={`mailto:${CONTACT_EMAIL}`}>{CONTACT_EMAIL}</a>
              </p>
              <p className="privacy-note">
                2027-01-01 변경: 카페 음료 비교에서 남기는 화면 이용 기록을 2항에 추가했습니다. 2026-12-30 변경: 방문 도장과 위치 확인 기록의 구분, 선택형 보고서·사진 처리와 인쇄·파일 저장 안내를 추가했습니다. 이 방침이 바뀌면 시행일을 고쳐 이 페이지에 먼저 알립니다.
              </p>
            </section>
          </article>
        </div>
        <Footer />
      </div>
    </>
  );
}
