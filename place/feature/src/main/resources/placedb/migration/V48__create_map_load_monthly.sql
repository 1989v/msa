-- 요금이 붙는 지도의 월 사용량. 화면이 지도를 띄우기 직전에 1 올리고, 상한에 닿으면 무료 지도를 띄운다.
CREATE TABLE map_load_monthly (
    provider    VARCHAR(32) NOT NULL COMMENT '지도 제공자 (PaidMapProvider)',
    usage_month VARCHAR(7)  NOT NULL COMMENT 'yyyy-MM (KST)',
    used        BIGINT      NOT NULL DEFAULT 0 COMMENT '이번 달에 띄운 횟수',
    PRIMARY KEY (provider, usage_month)
) ENGINE = InnoDB COMMENT '지도별 월 사용량';
