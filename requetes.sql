-- Les requêtes lisent surtout la vue « trafic », créée dans schema.sql.

-- 1. Combien de paquets autorisés et bloqués ?
SELECT action,
       COUNT(*) AS paquets,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM journal), 1) AS pourcentage
FROM trafic
GROUP BY action;

-- 2. Quelles sont les 5 adresses les plus bloquées ?
SELECT ip_source, COUNT(*) AS bloques
FROM trafic
WHERE action = 'BLOQUER'
GROUP BY ip_source
ORDER BY bloques DESC, ip_source
LIMIT 5;

-- 3. Quels services sont les plus attaqués, et sur quelle machine ?
SELECT service, port, machine, COUNT(*) AS bloques
FROM trafic
WHERE action = 'BLOQUER'
GROUP BY service, port, machine
ORDER BY bloques DESC, service
LIMIT 5;

-- 4. Qui fait un scan de ports ? (8 services ou plus essayés)
-- Un scan cherche les services ouverts : il en essaie beaucoup, très vite.
SELECT ip_source,
       COUNT(DISTINCT service) AS services,
       MIN(date_heure) AS debut,
       MAX(date_heure) AS fin
FROM trafic
GROUP BY ip_source
HAVING COUNT(DISTINCT service) >= 8;

-- 5. Qui insiste sur SSH ? (10 essais ou plus en une minute)
-- Signe d'une force brute : un robot réessaie sans arrêt pour deviner un mot de passe.
SELECT ip_source,
       strftime('%Y-%m-%d %H:%M', date_heure) AS minute,
       COUNT(*) AS essais
FROM trafic
WHERE service = 'SSH' AND action = 'BLOQUER'
GROUP BY ip_source, minute
HAVING COUNT(*) >= 10;

-- 6. Quelles règles ne servent jamais ?
-- LEFT JOIN garde aussi les règles qui n'ont aucun paquet dans le journal.
SELECT regles.id AS regle, regles.action, regles.description
FROM regles
LEFT JOIN journal ON journal.regle_id = regles.id
WHERE journal.id IS NULL;

-- 7. Quelles adresses souvent bloquées ont aussi réussi à passer ?
-- Ce sont les premières à mettre en liste noire.
SELECT ip_source,
       SUM(CASE WHEN action = 'BLOQUER'   THEN 1 ELSE 0 END) AS bloques,
       SUM(CASE WHEN action = 'AUTORISER' THEN 1 ELSE 0 END) AS autorises
FROM trafic
GROUP BY ip_source
HAVING bloques >= 5 AND autorises >= 1;
