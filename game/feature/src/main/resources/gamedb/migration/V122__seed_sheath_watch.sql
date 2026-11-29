-- Sheath Watch public beta: current approved free 2D action game, standalone from V113.
-- Public release uses PUBLISHED; beta remains the editorial label for this game.
-- V114-V121 are reserved by other local work; keep deployed migrations immutable.
INSERT INTO game (slug, title, description, title_en, description_en, thumbnail_url, cover_url,
                  engine_type, load_type, entry_url, orientation, supports_mobile, developer_name,
                  sdk_integrated, status, genre, tags, score_boards, released_at, content_updated_at, created_at, updated_at)
VALUES ('sheath-watch', '이게 왜 칼집에서 나와?',
        '장마다 칼집에서 무기를 한 번 직접 뽑고 종이를 찢고 나온 괴물을 베세요. 여섯 장은 각각 일반 라운드 두 번과 전용 보스 라운드로 이어집니다. 1-1, 1-2, 1-3 보스처럼 진행하며 각 장의 보스를 실제로 물리쳐야 다음 장으로 갑니다. 보스의 체력과 공격 예고를 보고 필요한 횟수만큼 베어 공격을 끊으세요. 라운드 사이에는 강화 공방에서 동전을 쓰고 직접 다음 라운드를 펼칩니다. 제목 화면의 보스 연전에서는 여섯 보스만 차례로 도전합니다. 장마다 한 번 직접 뽑고 기다려도 뽑기는 늘지 않습니다. 한 번 누른 동안 누적 길이 420까지 베며 손을 떼고 다시 눌러 이어 갑니다. 처치 동전으로 뽑기 확률, 베기 길이, 위력과 체력을 키웁니다. 짧은 연습은 실전과 분리됩니다. 여덟 무기마다 적중 시 12% 확률의 특수 효과가 있습니다. 강화 공방의 특수 효과 강화는 해당 판 동전 4개와 8개로 확률을 20%, 30%로 높입니다. 무기 뽑기 확률과 별개입니다. 뿅망치는 같은 적을 두 번 톡, 칼은 길고 곧게, 생선과 우산은 긋고 되긋기로 능동 기술을 씁니다. 커서 가까운 한 적에 K로도 발동하며 기술은 6초 대기합니다. 기본 베기는 그대로이고 효과 강화는 판마다 초기화됩니다.', 'Sheath Watch',
        'Draw manually once per chapter and freely slash paper creatures. Each of six chapters has two regular rounds and a dedicated boss round, labeled 1-1, 1-2 and 1-3 Boss. Defeat the actual chapter boss to advance. Watch boss health and attack warnings; slash the indicated number of times to interrupt. Between rounds, buy branching skills with earned coins and choose to continue. Select Boss Rush on the title to fight only the six chapter bosses, with a new draw at each chapter. Waiting never adds draws. Each continuous swipe spends up to 420 world units, then requires release and press again. A skippable tutorial keeps practice separate. The interface is in Korean. Each of eight weapons has a named on-hit special with 12% base chance. Special Effect Upgrades cost 4 then 8 run coins and raise it to 20% then 30%, separately from weapon draw odds. Double tap one target with a hammer, draw a long straight blade stroke, or reverse a fish or umbrella stroke to activate a six-second-cooldown skill. K targets one nearby enemy as a keyboard alternative. Base slicing stays intact; run upgrades reset each run.',
        '/games/sheath-watch/cover.svg', '/games/sheath-watch/cover.svg',
        'HTML5', 'IFRAME', '/games/sheath-watch/index.html', 'BOTH', 1, 'kgd',
        0, 'PUBLISHED', 'ACTION', '["singleplayer","beta"]', NULL,
        NOW(6), NOW(6), NOW(6), NOW(6))
ON DUPLICATE KEY UPDATE title=VALUES(title), description=VALUES(description), title_en=VALUES(title_en),
    description_en=VALUES(description_en), thumbnail_url=VALUES(thumbnail_url), cover_url=VALUES(cover_url),
    engine_type=VALUES(engine_type), load_type=VALUES(load_type), entry_url=VALUES(entry_url),
    orientation=VALUES(orientation), supports_mobile=VALUES(supports_mobile), developer_name=VALUES(developer_name),
    sdk_integrated=VALUES(sdk_integrated), status=VALUES(status), genre=VALUES(genre), tags=VALUES(tags),
    score_boards=VALUES(score_boards), released_at=COALESCE(released_at,VALUES(released_at)),
    content_updated_at=NOW(6), updated_at=NOW(6);

INSERT INTO game_stats (game_id, play_count, rating_sum, rating_count, weekly_play_count)
SELECT id,0,0,0,0 FROM game WHERE slug='sheath-watch'
ON DUPLICATE KEY UPDATE play_count=play_count;

-- Reconcile obsolete taxonomy on a database that already contains an earlier beta.
DELETE FROM game_tag_map WHERE game_id IN (SELECT id FROM game WHERE slug='sheath-watch')
    AND tag_slug <> 'beta';
INSERT INTO game_tag_map (game_id, tag_slug)
SELECT g.id, t.slug FROM game g CROSS JOIN
    (SELECT 'beta' AS slug) t
WHERE g.slug='sheath-watch' AND EXISTS (SELECT 1 FROM game_tag gt WHERE gt.slug=t.slug)
ON DUPLICATE KEY UPDATE tag_slug=VALUES(tag_slug);
