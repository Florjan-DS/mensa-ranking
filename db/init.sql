CREATE TABLE dishes (
    id          SERIAL PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    diet        TEXT NOT NULL CHECK (diet IN ('vegan', 'vegetarian', 'meat', 'fish')),
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0)
);

CREATE TABLE menu_entries (
    id        SERIAL PRIMARY KEY,
    dish_id   INTEGER NOT NULL REFERENCES dishes(id) ON DELETE CASCADE,
    served_on DATE NOT NULL,
    UNIQUE (dish_id, served_on)
);

CREATE TABLE users (
    id              SERIAL PRIMARY KEY,
    username        TEXT NOT NULL UNIQUE,
    hashed_password TEXT NOT NULL
);

CREATE TABLE ratings (
    id         SERIAL PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    dish_id    INTEGER NOT NULL REFERENCES dishes(id) ON DELETE CASCADE,
    stars      INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 10),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (user_id, dish_id)
);