-- What each finished study day came to, worked out from the events (005) and thrown away without
-- loss. `basis` names what it was worked out from; a day with another basis is worked out again.
CREATE TABLE progress (
    account INTEGER NOT NULL REFERENCES accounts ON DELETE CASCADE,
    day TEXT NOT NULL,
    basis TEXT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (account, day)
) WITHOUT ROWID;

-- When each account last saved a copy of its answers.
CREATE TABLE copies (
    account INTEGER PRIMARY KEY REFERENCES accounts ON DELETE CASCADE,
    saved TEXT NOT NULL
);
