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