-- T06 : schéma relationnel (PostgreSQL 16). Script relançable sans perte de données.

-- ---------- Boutique ----------
CREATE TABLE IF NOT EXISTS categories (
    id    text PRIMARY KEY,
    name  text NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id          text PRIMARY KEY,
    name        text NOT NULL,
    category    text NOT NULL REFERENCES categories (id),
    price       numeric(10, 2) NOT NULL CHECK (price > 0),
    rating      numeric(2, 1)  NOT NULL DEFAULT 0 CHECK (rating BETWEEN 0 AND 5),
    stock       integer        NOT NULL DEFAULT 0 CHECK (stock >= 0),
    emoji       text NOT NULL DEFAULT '',
    description text NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS products_category_idx ON products (category);

CREATE TABLE IF NOT EXISTS users (
    id            text PRIMARY KEY,
    name          text NOT NULL,
    email         text NOT NULL UNIQUE CHECK (email = lower(email)),
    password_hash text NOT NULL,
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS orders (
    id          text PRIMARY KEY,
    user_id     text NOT NULL REFERENCES users (id),
    total       numeric(12, 2) NOT NULL CHECK (total >= 0),
    status      text NOT NULL DEFAULT 'confirmed',
    full_name   text NOT NULL,
    address     text NOT NULL,
    city        text NOT NULL,
    postal_code text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS orders_user_idx ON orders (user_id);

CREATE TABLE IF NOT EXISTS order_items (
    order_id   text NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    product_id text NOT NULL REFERENCES products (id),
    quantity   integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(10, 2) NOT NULL CHECK (unit_price > 0),  -- prix au moment de l'achat
    PRIMARY KEY (order_id, product_id)
);

-- ---------- Tables analytiques (remplies par les scripts Spark de analytics/) ----------
-- Mêmes noms et mêmes colonnes que ce que les scripts écrivent. Pas de clés
-- étrangères : le jeu public contient des identifiants absents de la boutique.
CREATE TABLE IF NOT EXISTS kpi_global (kpi text, value double precision);
CREATE TABLE IF NOT EXISTS kpi_funnel (step integer, stage text, sessions bigint, pct_of_views double precision);
CREATE TABLE IF NOT EXISTS kpi_daily (day date, revenue double precision, orders bigint);
CREATE TABLE IF NOT EXISTS kpi_top_products (product_id text, units bigint, revenue double precision);
CREATE TABLE IF NOT EXISTS customer_segments (
    user_id text, recency integer, frequency bigint, monetary double precision,
    segment text, description text
);
CREATE TABLE IF NOT EXISTS segment_profiles (
    segment text, description text, customers bigint,
    recency double precision, frequency double precision, monetary double precision
);
CREATE TABLE IF NOT EXISTS recommendations (user_id text, product_id text, rank integer, score double precision);
CREATE INDEX IF NOT EXISTS recommendations_user_idx ON recommendations (user_id, rank);
CREATE TABLE IF NOT EXISTS popular_products (product_id text, score double precision);
