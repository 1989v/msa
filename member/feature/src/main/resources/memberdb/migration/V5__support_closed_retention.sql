ALTER TABLE support_requests ADD COLUMN closed_at TIMESTAMP(6) NULL;
UPDATE support_requests SET closed_at=CURRENT_TIMESTAMP(6) WHERE status='CLOSED';
CREATE INDEX support_closed_retention ON support_requests(status, closed_at);
