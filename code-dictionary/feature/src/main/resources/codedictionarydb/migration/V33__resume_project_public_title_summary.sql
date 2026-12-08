-- 회사에서 한 일은 공개면(`/portfolio`)에 공개용으로 따로 쓴 제목 · 요약만 내보낸다.
-- 이력서(게이트 뒤)가 쓰는 title · summary 에는 내부 이름과 성과 수치가 들어가 공개면에 그대로 둘 수 없고,
-- 일반화한 글로 덮어쓰면 이력서에서도 사라진다. 공개용 본문(V12)과 같은 이유로 컬럼을 따로 둔다.
ALTER TABLE resume_project
    ADD COLUMN public_title VARCHAR(200) NULL COMMENT '공개면 전용 제목 — 회사 업무는 이것이 있어야 공개면에 나간다' AFTER summary,
    ADD COLUMN public_summary VARCHAR(500) NULL COMMENT '공개면 전용 요약' AFTER public_title;

-- 이미 공개면에 나가 있는 회사 업무는 같은 글을 공개용 자리로 옮겨 둔다 — 공개 범위는 그대로이고 읽는 자리만 바뀐다.
-- 비공개 항목은 옮기지 않는다: 공개로 돌릴 때 공개용 글을 따로 써야 나간다.
UPDATE resume_project
   SET public_title = title,
       public_summary = summary
 WHERE company_id IS NOT NULL
   AND published = 1;
