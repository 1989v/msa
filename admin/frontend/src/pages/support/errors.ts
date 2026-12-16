export function supportError(error: unknown): string {
  const status = (error as { response?: { status?: number } })?.response?.status;
  if (status === 401) return '다시 로그인해 주세요';
  if (status === 403) return '문의 관리 권한이 없습니다';
  if (status === 404) return '문의 또는 계정을 찾을 수 없습니다';
  if (status === 400) return '입력 내용을 확인해 주세요';
  if (status === 409) return '내용이 변경되었습니다. 다시 불러온 뒤 확인해 주세요';
  if (status === 429) return '요청 한도에 도달했습니다. 잠시 후 다시 시도해 주세요';
  return '요청을 처리하지 못했습니다. 잠시 후 다시 시도해 주세요';
}
