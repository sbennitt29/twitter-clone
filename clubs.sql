
-- Demonstration club accounts for the 2026/27 season.

INSERT INTO users (username, password, description, is_club, display_name)
VALUES
    ('AFCBournemouth', 'bournemouth', 'The Cherries. Up the Cherries!', 1, 'AFC Bournemouth'),
    ('Arsenal', 'arsenal', 'The Gunners. North London.', 1, 'Arsenal'),
    ('AstonVilla', 'villa', 'Pride of Birmingham. Up the Villa!', 1, 'Aston Villa'),
    ('BrentfordFC', 'brentford', 'The Bees. West London.', 1, 'Brentford'),
    ('BrightonFC', 'brighton', 'The Seagulls. Together on the South Coast.', 1, 'Brighton & Hove Albion'),
    ('ChelseaFC', 'chelsea', 'The Blues. Pride of London.', 1, 'Chelsea'),
    ('CoventryCity', 'coventry', 'The Sky Blues. Play Up Sky Blues!', 1, 'Coventry City'),
    ('CrystalPalace', 'palace', 'The Eagles. South London.', 1, 'Crystal Palace'),
    ('Everton', 'everton', 'The Toffees. The Peoples Club.', 1, 'Everton'),
    ('FulhamFC', 'fulham', 'The Cottagers. Come on Fulham!', 1, 'Fulham'),
    ('HullCity', 'hull', 'The Tigers. Black and Amber.', 1, 'Hull City'),
    ('IpswichTown', 'ipswich', 'The Tractor Boys. Come on you Blues!', 1, 'Ipswich Town'),
    ('LeedsUnited', 'leeds', 'Marching on Together.', 1, 'Leeds United'),
    ('LiverpoolFC', 'liverpool', 'You Will Never Walk Alone.', 1, 'Liverpool'),
    ('ManCity', 'mancity', 'The Cityzens. Come on City!', 1, 'Manchester City'),
    ('ManUtd', 'manutd', 'The Red Devils. Glory Glory Man United.', 1, 'Manchester United'),
    ('NewcastleUnited', 'newcastle', 'The Magpies. Howay the Lads!', 1, 'Newcastle United'),
    ('NottinghamForest', 'nottingham', 'Come on you Reds!', 1, 'Nottingham Forest'),
    ('Sunderland', 'sunderland', 'The Black Cats. Ha''way the Lads!', 1, 'Sunderland'),
    ('TottenhamHotspur', 'tottenham', 'The Lilywhites. North London. To Dare Is To Do.', 1, 'Tottenham Hotspur')
ON CONFLICT(username) DO NOTHING;
