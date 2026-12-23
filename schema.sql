-- Base de données d'un journal de pare-feu (SQLite)

CREATE TABLE machines (
    id  INTEGER PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE,
    ip  TEXT NOT NULL UNIQUE
);

CREATE TABLE services (
    id        INTEGER PRIMARY KEY,
    nom       TEXT    NOT NULL UNIQUE,
    protocole TEXT    NOT NULL CHECK (protocole IN ('TCP', 'UDP')),
    port      INTEGER NOT NULL CHECK (port BETWEEN 1 AND 65535)
);

-- Les règles se lisent dans l'ordre : la première qui correspond décide.
CREATE TABLE regles (
    id          INTEGER PRIMARY KEY,
    action      TEXT NOT NULL CHECK (action IN ('AUTORISER', 'BLOQUER')),
    description TEXT NOT NULL
);

-- Une ligne par paquet vu par le pare-feu.
CREATE TABLE journal (
    id         INTEGER PRIMARY KEY,
    date_heure TEXT    NOT NULL,
    ip_source  TEXT    NOT NULL,
    machine_id INTEGER NOT NULL REFERENCES machines (id),
    service_id INTEGER NOT NULL REFERENCES services (id),
    regle_id   INTEGER NOT NULL REFERENCES regles (id)
);

-- Accélère les recherches par adresse quand le journal devient très long.
CREATE INDEX journal_par_ip ON journal (ip_source);

-- Le journal avec des noms à la place des numéros.
CREATE VIEW trafic AS
SELECT journal.date_heure,
       journal.ip_source,
       machines.nom AS machine,
       services.nom AS service,
       services.port,
       regles.action
FROM journal
JOIN machines ON machines.id = journal.machine_id
JOIN services ON services.id = journal.service_id
JOIN regles   ON regles.id   = journal.regle_id;
