CREATE TABLE support_grants (
 owner_key CHAR(64) PRIMARY KEY,
 attachments BOOLEAN NOT NULL DEFAULT FALSE,
 auto_fix BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE support_requests (
 id CHAR(36) PRIMARY KEY, owner_key CHAR(64) NOT NULL,
 service VARCHAR(20) NOT NULL, page_key VARCHAR(100) NOT NULL,
 category VARCHAR(20) NOT NULL, problem VARCHAR(30) NOT NULL,
 title VARCHAR(100), body TEXT, content_key CHAR(64) NOT NULL DEFAULT '',
 status VARCHAR(20) NOT NULL DEFAULT 'OPEN', created_at TIMESTAMP(6) NOT NULL,
 reply_code VARCHAR(40), analysis_code VARCHAR(40),
 job_state VARCHAR(20) NOT NULL DEFAULT 'READY', attempts INT NOT NULL DEFAULT 0,
 lease_token CHAR(36), lease_until TIMESTAMP(6), next_attempt TIMESTAMP(6) NOT NULL,
 completed_token CHAR(36),
 INDEX support_owner_created(owner_key, created_at),
 INDEX support_queue(job_state, next_attempt, lease_until)
);
CREATE TABLE support_rate_locks (key_hash CHAR(64) PRIMARY KEY);
CREATE TABLE support_rate_events (
 id BIGINT AUTO_INCREMENT PRIMARY KEY, key_hash CHAR(64) NOT NULL,
 kind VARCHAR(10) NOT NULL, occurred_at TIMESTAMP(6) NOT NULL,
 INDEX support_rate_window(key_hash, kind, occurred_at),
 INDEX support_rate_expiry(occurred_at),
 INDEX support_rate_ip_expiry(kind, occurred_at)
);
