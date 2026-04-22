-- Schema inicial do bot-carrossel
-- Executar uma vez: sqlite3 data/data.db < scripts/init_db.sql

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- ============================================================
-- Tabela: jobs
-- ============================================================
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    prompt TEXT NOT NULL,
    prompt_negativo TEXT,
    count INTEGER NOT NULL,
    aspect_ratio TEXT NOT NULL DEFAULT '1:1',
    estilo TEXT,
    modelo TEXT NOT NULL DEFAULT 'fal-ai/flux/dev',
    seed INTEGER,
    status TEXT NOT NULL CHECK (status IN (
        'processing',
        'pending_approval',
        'approved',
        'rejected',
        'regenerated',
        'failed'
    )),
    error_message TEXT,
    parent_job_id TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    updated_at TIMESTAMP,
    FOREIGN KEY (parent_job_id) REFERENCES jobs(id)
);

CREATE INDEX IF NOT EXISTS idx_jobs_user ON jobs(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);

-- ============================================================
-- Tabela: images
-- ============================================================
CREATE TABLE IF NOT EXISTS images (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    position INTEGER NOT NULL,
    url_r2 TEXT NOT NULL,
    url_fal TEXT,
    r2_key TEXT NOT NULL,
    approved INTEGER NOT NULL DEFAULT 0 CHECK (approved IN (0, 1)),
    created_at TIMESTAMP NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (job_id) REFERENCES jobs(id),
    UNIQUE (job_id, position)
);

CREATE INDEX IF NOT EXISTS idx_images_job ON images(job_id);
CREATE INDEX IF NOT EXISTS idx_images_approved ON images(approved) WHERE approved = 1;

-- ============================================================
-- Tabela: publications
-- ============================================================
CREATE TABLE IF NOT EXISTS publications (
    id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    caption TEXT NOT NULL,
    platforms TEXT NOT NULL,           -- JSON array de strings
    postforme_id TEXT,
    status TEXT NOT NULL CHECK (status IN (
        'pending',
        'published',
        'failed',
        'timed_out'
    )),
    webhook_received_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    FOREIGN KEY (job_id) REFERENCES jobs(id)
);

CREATE INDEX IF NOT EXISTS idx_pub_status ON publications(status);
CREATE INDEX IF NOT EXISTS idx_pub_job ON publications(job_id);

-- ============================================================
-- Virtual table FTS5 para busca full-text nos prompts
-- ============================================================
CREATE VIRTUAL TABLE IF NOT EXISTS jobs_fts USING fts5(
    job_id UNINDEXED,
    prompt,
    content='jobs',
    content_rowid='rowid'
);

-- Trigger de sincronização: INSERT
CREATE TRIGGER IF NOT EXISTS jobs_fts_insert AFTER INSERT ON jobs BEGIN
    INSERT INTO jobs_fts(rowid, job_id, prompt) VALUES (new.rowid, new.id, new.prompt);
END;

-- Trigger de sincronização: DELETE
CREATE TRIGGER IF NOT EXISTS jobs_fts_delete AFTER DELETE ON jobs BEGIN
    INSERT INTO jobs_fts(jobs_fts, rowid, job_id, prompt) VALUES('delete', old.rowid, old.id, old.prompt);
END;

-- Trigger de sincronização: UPDATE do prompt
CREATE TRIGGER IF NOT EXISTS jobs_fts_update AFTER UPDATE OF prompt ON jobs BEGIN
    INSERT INTO jobs_fts(jobs_fts, rowid, job_id, prompt) VALUES('delete', old.rowid, old.id, old.prompt);
    INSERT INTO jobs_fts(rowid, job_id, prompt) VALUES (new.rowid, new.id, new.prompt);
END;
