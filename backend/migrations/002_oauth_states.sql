
CREATE TABLE oauth_states (
    state VARCHAR(128) PRIMARY KEY,
    provider VARCHAR(40) NOT NULL,
    store_id INTEGER NOT NULL,
    business_id INTEGER NOT NULL,
    user_id VARCHAR(128) NOT NULL,
    client_id VARCHAR(255) NOT NULL,
    redirect_uri VARCHAR(1000) NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_oauth_states_store
        FOREIGN KEY (store_id)
        REFERENCES stores(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_oauth_states_business
        FOREIGN KEY (business_id)
        REFERENCES businesses(id)
        ON DELETE CASCADE
);

CREATE INDEX ix_oauth_states_provider
    ON oauth_states(provider);

CREATE INDEX ix_oauth_states_store_id
    ON oauth_states(store_id);

CREATE INDEX ix_oauth_states_business_id
    ON oauth_states(business_id);

CREATE INDEX ix_oauth_states_user_id
    ON oauth_states(user_id);

CREATE INDEX ix_oauth_states_expires_at
    ON oauth_states(expires_at);
