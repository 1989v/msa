-- Last Lift: ordinary public beta catalog registration; no manual collection placement.
-- Korean game UI; bilingual portal descriptions and guides. Local results only, no SDK score submission.
-- Append-only Flyway migration. Do not edit after deployment.
INSERT INTO game (slug, title, description, title_en, description_en, thumbnail_url, cover_url,
                  engine_type, load_type, entry_url, orientation, supports_mobile, developer_name,
                  sdk_integrated, status, genre, tags, score_boards, released_at, content_updated_at, created_at, updated_at)
VALUES ('last-lift', '마지막 승강기',
        '침수되는 광산에서 구리와 금의 벨트 운송로를 고치고 승강기를 직접 출발시켜 계약금 850을 지상으로 보내는 1인 자동화 퍼즐. 첫 출발과 지상 수령 350에서 장비 두 가지 중 하나를 무료로 선택하며, 장비의 이점과 대가에 맞춰 경로를 바꾼다. 설치와 철거는 무료이고 일시정지가 가능하다. 게임 화면은 한국어이며 최고 기록은 이 기기에만 저장된다.', 'Last Lift',
        'A single-player automation puzzle in a flooding mine. Repair copper and gold conveyor routes and dispatch the lift yourself to send 850 to the surface. After the first dispatch and at 350 delivered, choose one of two free equipment offers, balancing each benefit against its trade-off. Building and removal are free, and you can pause. The game interface is in Korean; best results are stored only on this device.',
        '/games/last-lift/cover.jpg', '/games/last-lift/cover.jpg',
        'HTML5', 'IFRAME', '/games/last-lift/index.html', 'LANDSCAPE', 1, 'kgd',
        0, 'BETA', 'PUZZLE', '["puzzle","automation","singleplayer","beta"]', NULL,
        NOW(6), NOW(6), NOW(6), NOW(6))
ON DUPLICATE KEY UPDATE title=VALUES(title), description=VALUES(description), title_en=VALUES(title_en),
    description_en=VALUES(description_en), thumbnail_url=VALUES(thumbnail_url), cover_url=VALUES(cover_url),
    engine_type=VALUES(engine_type), load_type=VALUES(load_type), entry_url=VALUES(entry_url),
    orientation=VALUES(orientation), supports_mobile=VALUES(supports_mobile), developer_name=VALUES(developer_name),
    sdk_integrated=VALUES(sdk_integrated), status=VALUES(status), genre=VALUES(genre), tags=VALUES(tags),
    score_boards=VALUES(score_boards), released_at=COALESCE(released_at,VALUES(released_at)),
    content_updated_at=NOW(6), updated_at=NOW(6);

INSERT INTO game_stats (game_id, play_count, rating_sum, rating_count, weekly_play_count)
SELECT id,0,0,0,0 FROM game WHERE slug='last-lift'
ON DUPLICATE KEY UPDATE play_count=play_count;

INSERT INTO game_tag_map (game_id,tag_slug)
SELECT g.id,t.slug FROM game g CROSS JOIN
    (SELECT 'puzzle' AS slug UNION ALL SELECT 'beta') t
WHERE g.slug='last-lift' AND EXISTS (SELECT 1 FROM game_tag gt WHERE gt.slug=t.slug)
ON DUPLICATE KEY UPDATE tag_slug=VALUES(tag_slug);
