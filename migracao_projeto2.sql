USE posts_app;

ALTER TABLE usuarios
    ADD COLUMN senha_hash VARCHAR(255) NULL;
