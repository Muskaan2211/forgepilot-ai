CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS repository_chunks (
  id UUID PRIMARY KEY,
  repository TEXT NOT NULL,
  path TEXT NOT NULL,
  start_line INTEGER NOT NULL,
  content TEXT NOT NULL,
  embedding VECTOR(1536),
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS repository_chunks_embedding_idx
ON repository_chunks USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

CREATE INDEX IF NOT EXISTS repository_chunks_repo_path_idx
ON repository_chunks (repository, path);
