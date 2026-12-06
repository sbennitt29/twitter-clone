-- Fictional sample posts for demonstration purposes.

-- Tottenham Hotspur welcome post
INSERT INTO messages (sender_id, message)
SELECT id, '## Come On You Spurs! 🤍

Welcome to the Tottenham Hotspur community.

**#COYS #THFC**'
FROM users
WHERE username = 'TottenhamHotspur';


-- Welcome posts from all clubs
INSERT INTO messages (sender_id, message)
SELECT id, '## Welcome to the ' || display_name || ' community!

This is your home for matchday discussions, club news,
and conversations with fellow supporters.'
FROM users
WHERE is_club = 1;


-- Matchday discussions
INSERT INTO messages (sender_id, message)
SELECT id, '**Matchday discussion**

What are your predictions for our next Premier League match?
Let us know in the replies!'
FROM users
WHERE is_club = 1;


-- Player discussions
INSERT INTO messages (sender_id, message)
SELECT id, 'Who has been your standout player for '
    || display_name || ' this season?'
FROM users
WHERE is_club = 1;


-- Transfer discussions
INSERT INTO messages (sender_id, message)
SELECT id, '## Transfer Talk

Which position should we prioritize strengthening
in the next transfer window?'
FROM users
WHERE is_club = 1;


-- Club history discussions
INSERT INTO messages (sender_id, message)
SELECT id, 'What is your favorite memory as a '
    || display_name || ' supporter? Share your story below!'
FROM users
WHERE is_club = 1;


-- Supporter appreciation
INSERT INTO messages (sender_id, message)
SELECT id, 'A huge thank you to all our supporters,
home and away. Football would not be the same without you!'
FROM users
WHERE is_club = 1;