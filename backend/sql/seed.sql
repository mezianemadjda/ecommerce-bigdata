-- Catalogue initial, identique à frontend/src/api/mockData.js.
-- ON CONFLICT DO NOTHING : relancer ne remet pas les stocks à zéro.
INSERT INTO categories (id, name) VALUES
    ('electronique', 'Électronique'),
    ('maison', 'Maison'),
    ('sport', 'Sport'),
    ('livres', 'Livres'),
    ('mode', 'Mode')
ON CONFLICT (id) DO NOTHING;

INSERT INTO products (id, name, category, price, rating, stock, emoji, description) VALUES
    ('p1', 'Casque audio sans fil', 'electronique', 79.9, 4.5, 25, '🎧', 'Casque Bluetooth à réduction de bruit, 30 h d''autonomie.'),
    ('p2', 'Montre connectée', 'electronique', 129, 4.2, 12, '⌚', 'Suivi de l''activité, du sommeil et notifications du téléphone.'),
    ('p3', 'Enceinte portable', 'electronique', 49.5, 4.4, 40, '🔊', 'Enceinte étanche, son à 360°, 12 h d''autonomie.'),
    ('p4', 'Clavier mécanique', 'electronique', 89, 4.7, 18, '⌨️', 'Clavier compact rétroéclairé, touches silencieuses.'),
    ('p5', 'Lampe de bureau LED', 'maison', 34.9, 4.1, 30, '💡', 'Lampe orientable, 3 températures de couleur, port USB.'),
    ('p6', 'Cafetière italienne', 'maison', 27, 4.6, 22, '☕', 'Cafetière en aluminium, 6 tasses, compatible tous feux.'),
    ('p7', 'Plante d''intérieur', 'maison', 19.9, 4.3, 15, '🪴', 'Plante facile d''entretien, livrée avec son pot.'),
    ('p8', 'Bougie parfumée', 'maison', 14.5, 3.9, 50, '🕯️', 'Cire végétale, parfum vanille, 40 h de combustion.'),
    ('p9', 'Tapis de yoga', 'sport', 29.9, 4.4, 35, '🧘', 'Tapis antidérapant de 6 mm, sangle de transport incluse.'),
    ('p10', 'Haltères réglables', 'sport', 64, 4.5, 10, '🏋️', 'Paire d''haltères de 2 à 10 kg, réglage rapide.'),
    ('p11', 'Gourde isotherme', 'sport', 22.9, 4.6, 60, '🥤', 'Garde au froid 24 h et au chaud 12 h, 750 ml.'),
    ('p12', 'Ballon de football', 'sport', 24.5, 4, 28, '⚽', 'Ballon taille 5, cousu main, pour terrain naturel ou synthétique.'),
    ('p13', 'Introduction au Big Data', 'livres', 39, 4.8, 20, '📘', 'Hadoop, Spark et l''écosystème des données massives expliqués simplement.'),
    ('p14', 'Le Machine Learning en pratique', 'livres', 42.5, 4.6, 14, '📗', 'Des algorithmes de recommandation jusqu''à la mise en production.'),
    ('p15', 'Roman policier', 'livres', 9.9, 4.2, 45, '📕', 'Une enquête haletante dans les rues de Marseille.'),
    ('p16', 'Carnet de notes', 'livres', 7.5, 4.1, 80, '📓', 'Carnet A5 à pages pointillées, couverture rigide.'),
    ('p17', 'Sweat à capuche', 'mode', 44.9, 4.3, 26, '🧥', 'Coton bio, coupe unisexe, plusieurs coloris.'),
    ('p18', 'Baskets de ville', 'mode', 69, 4.4, 16, '👟', 'Baskets légères et confortables pour tous les jours.'),
    ('p19', 'Casquette', 'mode', 17.9, 3.8, 38, '🧢', 'Casquette réglable en coton, visière incurvée.'),
    ('p20', 'Sac à dos', 'mode', 54, 4.7, 20, '🎒', 'Sac de 20 L avec compartiment ordinateur et poche antivol.')
ON CONFLICT (id) DO NOTHING;
