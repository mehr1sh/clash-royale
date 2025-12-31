# Royal Battle Analysts - Database Application

![Mario Coding](assets/mario.gif)

[![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Team](https://img.shields.io/badge/Team-Wrong%20Number-red?style=for-the-badge)](https://github.com/)

> **"He who controls the data, controls the Arena!"**

---

## Project Overview

Welcome to **Royal Battle Analysts**, the ultimate tool for analyzing Clash Royale gameplay data! This project implements a robust relational database system backed by **MySQL** and a sleek **Python (PyQt6)** GUI.

**Key Capabilities:**
- **Analyze Troop Stats**: Deep dive into HP, DPS, and Range.
- **Track Tournaments**: Monitor clan standings and prize pools.
- **Battle Logs**: Record and review battle outcomes with 3NF precision.
- **Player Leaderboards**: See who is dominating the arena.



[**Watch the Project Video**](https://drive.google.com/file/d/1oNiFuwbG0bCPXmnpXWyKzMwK1KczlDO7/view)

---

## Setup & Execution

### Prerequisites
Ensure you have the following ready to enter the arena:
- **MySQL Server**: Installed and running.
- **Python 3.x**: Your magic wand.
- **Dependencies**: Install them with a single spell:
  ```bash
  pip install pymysql PyQt6
  ```

### Database Initialization
1. Open your MySQL client (Workbench or CLI).
2. Run `schema.sql` to build the arena (create tables).
3. Run `populate.sql` to summon the troops (insert initial data).
   ```bash
   mysql -u root -p clash_royale_db < schema.sql
   mysql -u root -p clash_royale_db < populate.sql
  ```

### Running the Application
1. Navigate to the project directory.
2. Launch the dashboard:
   ```bash
   python main.py
   ```
3. Go to the **System** tab and click **Connect / Disconnect**.
4. Enter your MySQL credentials (e.g., user: `root`, password: `your_password`).

> **Note:** The password you enter is for your local MySQL server. We do not store it!

---

## Application Features

Explore the power of the database through these interactive commands.

<details>
<summary><strong>Data Queries (Read Operations)</strong></summary>

| Feature | Description |
| :--- | :--- |
| **List All Clans** | Find clan IDs, regions, and member counts. Essential for scouting! |
| **Player Leaderboard** | Top 100 players sorted by trophies. See who's on top! |
| **Card Encyclopedia** | Rarity, elixir cost, type, and arena unlock info for every card. |
| **Troop Analysis** | Detailed combat stats (HP, DPS, Range) via JOIN operations. |
| **Clan War Standings** | Tournament results, ranks, and points. |
| **Training Sessions** | Track player activity in the training grounds. |
| **Player Details** | Look up full profiles by Player ID (e.g., P001). |
| **Recent Battles** | Log of the last 50 battles with timestamps and outcomes. |

</details>

<details>
<summary><strong>Data Updates (Write Operations)</strong></summary>

| Feature | Description |
| :--- | :--- |
| **Insert New Player** | Register a new challenger! Requires ID, name, and stats. |
| **Create New Clan** | Establish a new clan with a unique ID and region. |
| **Buff/Nerf Troop** | Update stats like HP or DPS. Balance the game! |
| **Register for Tourney** | Sign up a clan for an upcoming tournament. |
| **Create Tournament** | Host a new event with a prize pool. |
| **Update Battle Outcome** | Correct a battle result (e.g., Draw -> Victory). |
| **Log Battle Event** | Insert detailed 3NF events (e.g., "Tower Destroyed" at X,Y). |
| **Change Player Clan** | Transfer a player or remove them from a clan. |
| **Delete Player** | Remove a player. **Warning:** Cascades to decks and stats! |
| **Delete Battle Record** | Erase a battle and its events from history. |

</details>

<details>
<summary><strong>System Utilities</strong></summary>

- **Connect / Disconnect**: Manage database connection.
- **Custom SQL Console**: Run raw SQL queries for advanced debugging.

</details>

---

## File Structure

```
DNA
 ┣ src
 ┃ ┣ main.py        # Application Entry Point
 ┃ ┣ schema.sql     # Database Schema (DDL)
 ┃ ┗ populate.sql   # Initial Data (DML)
 ┣ README.md        # You are here!
 ┗ reports          # Project Documentation
   ┣ phase-1.pdf
   ┣ phase-2.pdf
   ┣ phase-3.pdf 
```

---
