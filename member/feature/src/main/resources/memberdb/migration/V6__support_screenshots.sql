CREATE TABLE support_screenshots (
 ticket_id CHAR(36) PRIMARY KEY,
 image_data MEDIUMBLOB NOT NULL,
 CONSTRAINT support_screenshot_ticket FOREIGN KEY (ticket_id) REFERENCES support_requests(id) ON DELETE CASCADE
);
