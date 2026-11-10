CREATE TABLE IF NOT EXISTS matches (
    id SERIAL PRIMARY KEY,
    home_team TEXT NOT NULL CHECK (length(trim(home_team)) > 0),
    away_team TEXT NOT NULL CHECK (length(trim(away_team)) > 0),
    home_score INTEGER NOT NULL CHECK (home_score >= 0),
    away_score INTEGER NOT NULL CHECK (away_score >= 0)
);
