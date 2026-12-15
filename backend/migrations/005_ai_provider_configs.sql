CREATE TABLE IF NOT EXISTS ai_provider_configs (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(128) NOT NULL UNIQUE,
    provider VARCHAR(32) NOT NULL DEFAULT 'ollama',
    base_url VARCHAR(1000) NOT NULL DEFAULT 'http://127.0.0.1:11434',
    model VARCHAR(180) NOT NULL DEFAULT '',
    api_key_encrypted TEXT NULL,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_ai_provider_configs_provider CHECK (provider IN ('ollama', 'openai_compatible', 'anthropic'))
);
CREATE INDEX IF NOT EXISTS ix_ai_provider_configs_user_id ON ai_provider_configs(user_id);
