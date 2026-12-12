--db/init.sql
--execute automatically when the container is crated

CREATE TABLE IF NOT EXISTS page_visits (
    id INT AUTO_INCREMENT PRIMARY KEY,
    visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

--add new visit record
INSERT INTO page_visits () VALUES ();
