import { retryAfterSeconds, waitDuration } from './writePolicy';

export function supportError(error: unknown): string {
  const response = (error as { response?: { status?: number; data?: { error?: { code?: string } } } })?.response;
  const status = response?.status;
  if (status === 400 && response?.data?.error?.code === 'SUPPORT_PERSONAL_DATA') return '연락처나 개인정보, 인터넷 주소 또는 HTML이 포함되어 있습니다. 해당 내용을 지우고 다시 접수해 주세요';
  if (status === 429) {
    const seconds = retryAfterSeconds(error);
    const wait = seconds ? ` ${waitDuration(seconds)} 뒤 다시 시도해 주세요.` : ' 잠시 후 다시 시도해 주세요.';
    return (response?.data?.error?.code === 'SUPPORT_WRITE_SUSPENDED'
      ? '반복된 접수로 문의 작성이 잠시 제한되었습니다.'
      : '요청 한도에 도달했습니다.') + wait;
  }
  if (status === 401) return '다시 로그인해 주세요';
  if (status === 403) return '이 화면을 볼 권한이 없습니다';
  if (status === 404) return '문의를 찾을 수 없습니다';
  if (status === 400) return '입력 내용을 확인해 주세요';
  return '요청을 처리하지 못했습니다. 잠시 후 다시 시도해 주세요';
}
