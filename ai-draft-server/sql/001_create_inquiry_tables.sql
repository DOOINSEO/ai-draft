CREATE TABLE IF NOT EXISTS inquiries (
  inquiry_id BIGINT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(200) NOT NULL,
  content TEXT NOT NULL,
  author VARCHAR(100) NULL,
  status ENUM('WAITING', 'DRAFTED', 'ANSWERED') NOT NULL DEFAULT 'WAITING',
  final_answer TEXT NULL,
  answered_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS inquiry_ai_drafts (
  draft_id BIGINT PRIMARY KEY AUTO_INCREMENT,
  inquiry_id BIGINT NOT NULL,
  normalized_question TEXT NOT NULL,
  predicted_category VARCHAR(100) NOT NULL,
  category_score DECIMAL(5, 4) NOT NULL,
  references_json JSON NOT NULL,
  draft_answer TEXT NULL,
  status ENUM('SUCCESS', 'PARTIAL_SUCCESS', 'FAIL') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_inquiry_ai_drafts_inquiry
    FOREIGN KEY (inquiry_id) REFERENCES inquiries(inquiry_id)
    ON DELETE CASCADE
);

CREATE INDEX idx_inquiries_status_created_at
  ON inquiries (status, created_at);

CREATE INDEX idx_inquiry_ai_drafts_inquiry_created_at
  ON inquiry_ai_drafts (inquiry_id, created_at);
