-- 내려 둔 데드라인을 새로 만든 판으로 다시 공개한다. 이름, 소개, 표지는 게임 폴더의 metadata.json 이 넣는다.
-- metadata.json 은 DRAFT 행의 상태를 바꾸지 않으므로 여기서 바꾼다. 새 게임 목록에도 오르도록 공개 시각을 지금으로 한다.
UPDATE game
SET status = 'BETA', released_at = NOW(6), updated_at = NOW(6)
WHERE slug = 'deadline' AND status = 'DRAFT';
