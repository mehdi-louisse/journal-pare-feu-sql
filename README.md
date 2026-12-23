# Journal de pare-feu en SQL

Une base SQLite qui enregistre une journée de trafic vue par un pare-feu, et 7 requêtes SQL pour retrouver les attaques cachées dedans.

<img src="captures/attaques.png" alt="Résultats : un scan de ports, une force brute SSH, une règle inutile et l'adresse qui a réussi à passer" width="700">

## Les questions

1. Combien de paquets autorisés et bloqués ?
2. Quelles sont les 5 adresses les plus bloquées ?
3. Quels services sont les plus attaqués, et sur quelle machine ?
4. Qui fait un scan de ports ?
5. Qui insiste sur SSH (force brute) ?
6. Quelles règles ne servent jamais ?
7. Quelles adresses souvent bloquées ont aussi réussi à passer ?

Par exemple, pour trouver le scan de ports :

```sql
SELECT ip_source, COUNT(DISTINCT service) AS services
FROM trafic
GROUP BY ip_source
HAVING COUNT(DISTINCT service) >= 8;
```

## Les tables

```mermaid
erDiagram
    machines ||--o{ journal : "reçoit"
    services ||--o{ journal : "est visé par"
    regles ||--o{ journal : "décide pour"
    journal {
        int id PK
        text date_heure
        text ip_source
        int machine_id FK
        int service_id FK
        int regle_id FK
    }
    machines {
        int id PK
        text nom
        text ip
    }
    services {
        int id PK
        text nom
        text protocole
        int port
    }
    regles {
        int id PK
        text action
        text description
    }
```

## Lancement

Python 3.8+ (rien à installer) :

```bash
python lancer.py
```

Le programme crée aussi `journal.db`, à ouvrir avec [DB Browser for SQLite](https://sqlitebrowser.org) pour essayer ses propres requêtes. Tests : `python -m unittest tests`.

## Fichiers

* `schema.sql` : tables, clés étrangères, index et vue `trafic`
* `donnees.sql` : 460 paquets fictifs, créés par `generer_donnees.py`
* `requetes.sql` : les 7 requêtes, commentées
* `lancer.py` : crée la base et affiche les résultats

## Contexte

Projet perso, décembre 2026, code et données générés avec Claude (IA). Même type de règles que mon jeu [Pare-feu](https://github.com/mehdi-louisse/jeu-pare-feu).
