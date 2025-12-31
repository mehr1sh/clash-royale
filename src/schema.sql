-- =====================================================
-- CLASH ROYALE DATABASE SCHEMA (3NF COMPLIANT)
-- Royal Battle Analysts - Theoretical Matchup Analyzer
-- Team 62 - Wrong Number
-- Phase 4: Database Implementation
-- ALL TABLE NAMES: lowercase_with_underscores
-- =====================================================

-- Drop existing database if exists and create fresh
DROP DATABASE IF EXISTS clash_royale_db;
CREATE DATABASE clash_royale_db;
USE clash_royale_db;

-- =====================================================
-- STRONG ENTITIES
-- =====================================================

-- clan: Groups of players
CREATE TABLE clan (
    clan_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    clan_trophies INT NOT NULL DEFAULT 0,
    description TEXT,
    created_date DATE NOT NULL,
    region VARCHAR(50),
    member_count INT NOT NULL DEFAULT 0,
    CHECK (clan_trophies >= 0),
    CHECK (member_count >= 0 AND member_count <= 50)
);

-- player: Game players with stats
-- Includes favorite_card to support main_app.py
CREATE TABLE player (
    player_id VARCHAR(20) PRIMARY KEY,
    clan_id VARCHAR(20),
    name VARCHAR(100) NOT NULL,
    king_tower_level INT NOT NULL,
    trophies INT NOT NULL,
    win_rate DECIMAL(5,2) DEFAULT 0.00,
    wins INT DEFAULT 0,
    losses INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    joined_date DATE NOT NULL,
    highest_trophies INT,
    favorite_card VARCHAR(100),
    FOREIGN KEY (clan_id) REFERENCES clan(clan_id) ON DELETE SET NULL,
    CHECK (king_tower_level BETWEEN 1 AND 14),
    CHECK (trophies >= 0),
    CHECK (wins >= 0),
    CHECK (losses >= 0),
    CHECK (highest_trophies >= trophies)
);

-- card: All playable cards
CREATE TABLE card (
    card_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    rarity ENUM('Common', 'Rare', 'Epic', 'Legendary', 'Champion') NOT NULL,
    elixir_cost INT NOT NULL,
    card_type ENUM('Troop', 'Spell', 'Building') NOT NULL,
    can_spawn BOOLEAN DEFAULT FALSE,
    description TEXT,
    unlock_arena VARCHAR(50),
    release_date DATE,
    CHECK (elixir_cost BETWEEN 0 AND 10)
);

-- tournament: Competitive events
CREATE TABLE tournament (
    tournament_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME,
    tournament_type ENUM('Global Tournament', 'Special Challenge', 'Clan War', 'Private') NOT NULL,
    prize_pool DECIMAL(12,2),
    max_participants INT,
    status ENUM('Upcoming', 'Active', 'Completed', 'Cancelled') DEFAULT 'Upcoming',
    entry_fee DECIMAL(10,2) DEFAULT 0,
    CHECK (end_date IS NULL OR end_date >= start_date),
    CHECK (prize_pool >= 0),
    CHECK (entry_fee >= 0)
);

-- guild: Clan management organizations
CREATE TABLE guild (
    guild_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    established_date DATE NOT NULL,
    headquarters_region VARCHAR(100),
    total_clans_managed INT DEFAULT 0,
    prestige_level INT DEFAULT 1,
    CHECK (total_clans_managed >= 0),
    CHECK (prestige_level BETWEEN 1 AND 10)
);

-- training_ground: Practice facilities
CREATE TABLE training_ground (
    training_ground_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    clan_id VARCHAR(20),
    location VARCHAR(200),
    capacity INT NOT NULL,
    facility_type ENUM('Arena', 'Practice Range', 'Combat Simulator', 'Strategy Room') NOT NULL,
    is_operational BOOLEAN DEFAULT TRUE,
    established_date DATE NOT NULL,
    FOREIGN KEY (clan_id) REFERENCES clan(clan_id) ON DELETE CASCADE,
    CHECK (capacity > 0)
);

-- item: Training equipment
CREATE TABLE item (
    item_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    item_type ENUM('Performance Analyzer', 'Training Equipment', 'Strategy Guide', 'Simulation Tool') NOT NULL,
    rarity ENUM('Common', 'Rare', 'Epic', 'Legendary') NOT NULL,
    effectiveness_rating INT,
    description TEXT,
    acquisition_date DATE,
    CHECK (effectiveness_rating BETWEEN 1 AND 10)
);

-- battle: Match records
CREATE TABLE battle (
    battle_id VARCHAR(20) PRIMARY KEY,
    arena_name VARCHAR(100) NOT NULL,
    start_time DATETIME NOT NULL,
    end_time DATETIME,
    outcome ENUM('Victory', 'Defeat', 'Draw') NOT NULL,
    duration INT,
    battle_type ENUM('1v1', '2v2', 'Tournament', 'Friendly', 'Clan War') DEFAULT '1v1',
    total_elixir_used INT,
    CHECK (duration >= 0),
    CHECK (end_time IS NULL OR end_time > start_time),
    CHECK (total_elixir_used >= 0)
);

-- =====================================================
-- WEAK ENTITIES
-- =====================================================

-- deck: Player deck configurations (weak entity - depends on player)
-- 3NF Compliance: PK is deck_id, but logical key (player_id, slot) is enforced via UNIQUE.
-- avg_elixir_cost is a derived attribute maintained by triggers to ensure consistency.
CREATE TABLE deck (
    deck_id VARCHAR(20) PRIMARY KEY,
    player_id VARCHAR(20) NOT NULL,
    deck_slot_number INT NOT NULL,
    deck_name VARCHAR(150),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME NOT NULL,
    last_used DATETIME,
    total_wins INT DEFAULT 0,
    total_losses INT DEFAULT 0,
    avg_elixir_cost DECIMAL(3,1) DEFAULT 0.0,
    FOREIGN KEY (player_id) REFERENCES player(player_id) ON DELETE CASCADE,
    UNIQUE (player_id, deck_slot_number),
    CHECK (deck_slot_number BETWEEN 1 AND 5),
    CHECK (total_wins >= 0),
    CHECK (total_losses >= 0),
    CHECK (avg_elixir_cost BETWEEN 0 AND 10)
);

-- battle_event: In-battle events (weak entity - depends on battle)
-- Updated to include coordinates and details per Phase 3 Relational Model
CREATE TABLE battle_event (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    battle_id VARCHAR(20) NOT NULL,
    player_number INT NOT NULL,
    event_type ENUM('Card Played', 'Tower Destroyed', 'Spell Cast', 'Troop Deployed', 'Building Placed') NOT NULL,
    timestamp_in_battle INT NOT NULL,
    card_id VARCHAR(20),
    elixir_spent INT,
    damage_dealt INT DEFAULT 0,
    tower_destroyed BOOLEAN DEFAULT FALSE,
    tower_type ENUM('King Tower', 'Princess Tower', 'Arena Tower') NULL,
    coordinate_x DECIMAL(5,2) DEFAULT NULL,
    coordinate_y DECIMAL(5,2) DEFAULT NULL,
    details TEXT DEFAULT NULL,
    FOREIGN KEY (battle_id) REFERENCES battle(battle_id) ON DELETE CASCADE,
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE SET NULL,
    CHECK (player_number IN (1, 2)),
    CHECK (timestamp_in_battle >= 0),
    CHECK (elixir_spent >= 0 AND elixir_spent <= 10),
    CHECK (damage_dealt >= 0)
);

-- =====================================================
-- SPECIALIZATION (ISA relationship from CARD)
-- =====================================================

-- troop: Troop-type cards
CREATE TABLE troop (
    card_id VARCHAR(20) PRIMARY KEY,
    hit_points INT NOT NULL,
    damage_per_second INT NOT NULL,
    damage_type ENUM('Single Target', 'Area Splash', 'Chain') NOT NULL,
    movement_speed ENUM('Very Slow','Slow','Medium','Fast','Very Fast') NOT NULL,
    range_tiles DECIMAL(3,1) NOT NULL,
    hit_speed DECIMAL(3,1) NOT NULL,
    targets ENUM('Ground', 'Air', 'Both') NOT NULL,
    count INT DEFAULT 1,
    on_hit_effect VARCHAR(200),
    death_effect VARCHAR(200),
    can_jump_bridge BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    CHECK (hit_points > 0),
    CHECK (damage_per_second >= 0),
    CHECK (range_tiles >= 0),
    CHECK (hit_speed > 0),
    CHECK (count >= 1)
);

-- spell: Spell-type cards
CREATE TABLE spell (
    card_id VARCHAR(20) PRIMARY KEY,
    radius DECIMAL(4,1),
    duration DECIMAL(4,1) DEFAULT 0,
    damage INT DEFAULT 0,
    crown_tower_damage INT DEFAULT 0,
    effect_type ENUM('Damage', 'Buff', 'Debuff', 'Stun', 'Freeze', 'Knockback', 'Healing') NOT NULL,
    targets ENUM('Ground', 'Air', 'Both', 'Structures') NOT NULL,
    special_effects VARCHAR(300),
    spawns_units VARCHAR(100),
    projectile_speed ENUM('Instant', 'Fast', 'Medium', 'Slow') DEFAULT 'Instant',
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    CHECK (radius >= 0),
    CHECK (duration >= 0),
    CHECK (damage >= 0),
    CHECK (crown_tower_damage >= 0)
);

-- building: Building-type cards
CREATE TABLE building (
    card_id VARCHAR(20) PRIMARY KEY,
    hit_points INT NOT NULL,
    building_type ENUM('Defensive', 'Spawner', 'Special') NOT NULL,
    lifetime INT NOT NULL,
    range_tiles DECIMAL(3,1),
    damage_per_second INT DEFAULT 0,
    targets ENUM('Ground', 'Air', 'Both') NOT NULL,
    spawn_speed DECIMAL(4,1),
    spawns_unit VARCHAR(100),
    special_ability VARCHAR(300),
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    CHECK (hit_points > 0),
    CHECK (lifetime > 0),
    CHECK (range_tiles >= 0),
    CHECK (damage_per_second >= 0)
);

-- =====================================================
-- JUNCTION TABLES (Many-to-Many relationships)
-- =====================================================

-- deck_card: Cards in decks (8 cards per deck)
-- 3NF Compliance: slot_position depends on both keys (deck+card).
CREATE TABLE deck_card (
    deck_id VARCHAR(20),
    card_id VARCHAR(20),
    slot_position INT NOT NULL,
    card_level INT DEFAULT 1,
    times_played INT DEFAULT 0,
    PRIMARY KEY (deck_id, card_id),
    FOREIGN KEY (deck_id) REFERENCES deck(deck_id) ON DELETE CASCADE,
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    CHECK (slot_position BETWEEN 1 AND 8),
    CHECK (card_level BETWEEN 1 AND 14),
    CHECK (times_played >= 0)
);

-- clan_tournament: Clan tournament participation
CREATE TABLE clan_tournament (
    clan_id VARCHAR(20),
    tournament_id VARCHAR(20),
    participation_date DATETIME NOT NULL,
    clan_rank INT,
    total_points INT DEFAULT 0,
    members_participated INT DEFAULT 0,
    PRIMARY KEY (clan_id, tournament_id),
    FOREIGN KEY (clan_id) REFERENCES clan(clan_id) ON DELETE CASCADE,
    FOREIGN KEY (tournament_id) REFERENCES tournament(tournament_id) ON DELETE CASCADE,
    CHECK (clan_rank > 0),
    CHECK (total_points >= 0),
    CHECK (members_participated >= 0)
);

-- player_training_ground: Player training sessions
CREATE TABLE player_training_ground (
    player_id VARCHAR(20),
    training_ground_id VARCHAR(20),
    joined_date DATE NOT NULL,
    total_sessions INT DEFAULT 0,
    total_hours DECIMAL(6,1) DEFAULT 0.0,
    skill_improvement_rating INT,
    PRIMARY KEY (player_id, training_ground_id),
    FOREIGN KEY (player_id) REFERENCES player(player_id) ON DELETE CASCADE,
    FOREIGN KEY (training_ground_id) REFERENCES training_ground(training_ground_id) ON DELETE CASCADE,
    CHECK (total_sessions >= 0),
    CHECK (total_hours >= 0),
    CHECK (skill_improvement_rating BETWEEN 1 AND 10)
);

-- battle_participation: Players in battles
CREATE TABLE battle_participation (
    battle_id VARCHAR(20),
    player_id VARCHAR(20),
    deck_id VARCHAR(20),
    team_number INT NOT NULL,
    crowns_earned INT DEFAULT 0,
    damage_dealt INT DEFAULT 0,
    elixir_leaked INT DEFAULT 0,
    cards_played INT DEFAULT 0,
    result ENUM('Win', 'Loss', 'Draw') NOT NULL,
    PRIMARY KEY (battle_id, player_id),
    FOREIGN KEY (battle_id) REFERENCES battle(battle_id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES player(player_id) ON DELETE CASCADE,
    FOREIGN KEY (deck_id) REFERENCES deck(deck_id) ON DELETE SET NULL,
    CHECK (team_number IN (1, 2)),
    CHECK (crowns_earned BETWEEN 0 AND 3),
    CHECK (damage_dealt >= 0),
    CHECK (elixir_leaked >= 0),
    CHECK (cards_played >= 0)
);

-- card_subtype: Card category tags (multi-valued attribute handled for 1NF)
CREATE TABLE card_subtype (
    card_id VARCHAR(20),
    subtype VARCHAR(50),
    PRIMARY KEY (card_id, subtype),
    FOREIGN KEY (card_id) REFERENCES card(card_id) ON DELETE CASCADE
);

-- =====================================================
-- SPECIAL RELATIONSHIPS
-- =====================================================

-- card_spawn: Cards spawning other cards (recursive relationship)
CREATE TABLE card_spawn (
    spawner_card_id VARCHAR(20),
    spawned_card_id VARCHAR(20),
    spawn_count INT NOT NULL,
    spawn_interval DECIMAL(4,1) DEFAULT 0.0,
    spawn_condition VARCHAR(200),
    PRIMARY KEY (spawner_card_id, spawned_card_id),
    FOREIGN KEY (spawner_card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    FOREIGN KEY (spawned_card_id) REFERENCES card(card_id) ON DELETE CASCADE,
    CHECK (spawn_count > 0),
    CHECK (spawn_interval >= 0)
);

-- guild_management: Guild-Clan-TrainingGround (ternary relationship)
CREATE TABLE guild_management (
    guild_id VARCHAR(20),
    clan_id VARCHAR(20),
    training_ground_id VARCHAR(20),
    management_start_date DATE NOT NULL,
    management_end_date DATE,
    role VARCHAR(100),
    authority_level ENUM('Full', 'Partial', 'Advisory') DEFAULT 'Partial',
    PRIMARY KEY (guild_id, clan_id, training_ground_id),
    FOREIGN KEY (guild_id) REFERENCES guild(guild_id) ON DELETE CASCADE,
    FOREIGN KEY (clan_id) REFERENCES clan(clan_id) ON DELETE CASCADE,
    FOREIGN KEY (training_ground_id) REFERENCES training_ground(training_ground_id) ON DELETE CASCADE,
    CHECK (management_end_date IS NULL OR management_end_date >= management_start_date)
);

-- item_training_session: Item usage in training
CREATE TABLE item_training_session (
    item_id VARCHAR(20),
    player_id VARCHAR(20),
    training_ground_id VARCHAR(20),
    session_date DATETIME NOT NULL,
    duration_minutes INT NOT NULL,
    effectiveness_score INT,
    notes TEXT,
    PRIMARY KEY (item_id, player_id, training_ground_id, session_date),
    FOREIGN KEY (item_id) REFERENCES item(item_id) ON DELETE CASCADE,
    FOREIGN KEY (player_id) REFERENCES player(player_id) ON DELETE CASCADE,
    FOREIGN KEY (training_ground_id) REFERENCES training_ground(training_ground_id) ON DELETE CASCADE,
    CHECK (duration_minutes > 0),
    CHECK (effectiveness_score BETWEEN 1 AND 10)
);

-- =====================================================
-- INDEXES FOR PERFORMANCE
-- =====================================================

CREATE INDEX idx_player_trophies ON player(trophies DESC);
CREATE INDEX idx_player_clan ON player(clan_id);
CREATE INDEX idx_card_rarity ON card(rarity);
CREATE INDEX idx_card_type ON card(card_type);
CREATE INDEX idx_battle_time ON battle(start_time DESC);
CREATE INDEX idx_battle_arena ON battle(arena_name);
CREATE INDEX idx_deck_player ON deck(player_id);
CREATE INDEX idx_tournament_status ON tournament(status);
CREATE INDEX idx_battle_event_battle ON battle_event(battle_id);

-- =====================================================
-- TRIGGERS
-- =====================================================

-- Trigger: Auto-calculate player win_rate
DELIMITER //
CREATE TRIGGER update_player_winrate
BEFORE UPDATE ON player
FOR EACH ROW
BEGIN
    IF (NEW.wins + NEW.losses) > 0 THEN
        SET NEW.win_rate = (NEW.wins * 100.0) / (NEW.wins + NEW.losses);
    END IF;
END//
DELIMITER ;

-- Trigger: Auto-update clan member_count on player insert
DELIMITER //
CREATE TRIGGER update_clan_member_count_insert
AFTER INSERT ON player
FOR EACH ROW
BEGIN
    IF NEW.clan_id IS NOT NULL THEN
        UPDATE clan SET member_count = member_count + 1 WHERE clan_id = NEW.clan_id;
    END IF;
END//
DELIMITER ;

-- Trigger: Auto-update clan member_count on player delete
DELIMITER //
CREATE TRIGGER update_clan_member_count_delete
AFTER DELETE ON player
FOR EACH ROW
BEGIN
    IF OLD.clan_id IS NOT NULL THEN
        UPDATE clan SET member_count = member_count - 1 WHERE clan_id = OLD.clan_id;
    END IF;
END//
DELIMITER ;

-- Trigger: Validate deck has max 8 cards
DELIMITER //
CREATE TRIGGER validate_deck_card_count
BEFORE INSERT ON deck_card
FOR EACH ROW
BEGIN
    DECLARE card_count INT;
    SELECT COUNT(*) INTO card_count FROM deck_card WHERE deck_id = NEW.deck_id;
    IF card_count >= 8 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Deck cannot have more than 8 cards';
    END IF;
END//
DELIMITER ;

-- Trigger: Auto-calculate deck avg_elixir_cost
DELIMITER //
CREATE TRIGGER update_deck_avg_elixir
AFTER INSERT ON deck_card
FOR EACH ROW
BEGIN
    UPDATE deck d
    SET d.avg_elixir_cost = (
        SELECT AVG(c.elixir_cost)
        FROM deck_card dc
        JOIN card c ON dc.card_id = c.card_id
        WHERE dc.deck_id = NEW.deck_id
    )
    WHERE d.deck_id = NEW.deck_id;
END//
DELIMITER ;

-- =====================================================
-- VIEWS
-- =====================================================

-- View: Player Leaderboard
CREATE VIEW player_leaderboard AS
SELECT 
    p.player_id,
    p.name AS player_name,
    p.trophies,
    p.king_tower_level,
    p.wins,
    p.losses,
    p.win_rate,
    c.name AS clan_name,
    c.clan_trophies
FROM player p
LEFT JOIN clan c ON p.clan_id = c.clan_id
WHERE p.is_active = TRUE
ORDER BY p.trophies DESC;

-- View: Card Usage Statistics
CREATE VIEW card_usage_stats AS
SELECT 
    c.card_id,
    c.name AS card_name,
    c.rarity,
    c.elixir_cost,
    COUNT(DISTINCT dc.deck_id) AS decks_using_card,
    SUM(dc.times_played) AS total_times_played
FROM card c
LEFT JOIN deck_card dc ON c.card_id = dc.card_id
GROUP BY c.card_id, c.name, c.rarity, c.elixir_cost;

-- View: Deck Performance
CREATE VIEW deck_performance AS
SELECT 
    d.deck_id,
    d.deck_name,
    p.name AS player_name,
    d.total_wins,
    d.total_losses,
    d.avg_elixir_cost,
    CASE 
        WHEN (d.total_wins + d.total_losses) > 0 
        THEN ROUND((d.total_wins * 100.0) / (d.total_wins + d.total_losses), 2)
        ELSE 0 
    END AS win_percentage
FROM deck d
JOIN player p ON d.player_id = p.player_id
WHERE d.is_active = TRUE;

-- =====================================================
SELECT 'Database schema created successfully!' AS Status;