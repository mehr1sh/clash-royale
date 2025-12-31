#!/usr/bin/env python3
"""
main_app.py

Wayland-safe, polished PyQt6 GUI (Clash Royale themed) for Phase-4 DB.
- SECURITY: All queries are parameterized (NO SQL Injection).
- INTEGRITY: Transaction support (Commit/Rollback) for all updates.
- UI: Visual highlights for active tabs.
- DATA: Includes comprehensive queries for Phase 3 schema.
"""

import sys
import os
import pymysql
import pymysql.cursors
from datetime import date, datetime
from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtCore import Qt, QUrl, QPropertyAnimation, QEasingCurve, QSortFilterProxyModel

# ---------- Configuration (EDIT THIS) ----------
BACKGROUND_IMAGE = "image1.png"  

CLICK_SOUND_FILE = os.path.join(os.path.dirname(__file__), "click.wav")
SPLASH_SOUND_FILE = os.path.join(os.path.dirname(__file__), "splash.wav")
CUSTOM_FONT_FILE = os.path.join(os.path.dirname(__file__), "Supercell.ttf")

APP_TITLE = "Clash Royale — Royal Battle Analysts"
DB_NAME = "clash_royale_db"

# ---------- DB helpers ----------
def get_conn(username, password, host='localhost', db=DB_NAME):
    """Establish a database connection with Autocommit OFF for transaction safety."""
    try:
        conn = pymysql.connect(
            host=host,
            user=username,
            password=password,
            database=db,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False  # Important for Data Integrity
        )
        return conn
    except pymysql.Error as e:
        QtWidgets.QMessageBox.critical(None, "DB Connection Error", f"Could not connect to DB:\n{e}")
        return None

def fetchall(conn, sql, params=()):
    """Safe SELECT execution using parameters."""
    try:
        with conn.cursor() as cur:
            # SECURITY: params are passed separately, preventing Injection
            cur.execute(sql, params)
            return cur.fetchall()
    except pymysql.Error as e:
        QtWidgets.QMessageBox.critical(None, "SQL Error", f"{e}\n\nSQL: {sql}\nParams: {params}")
        return None

def execute_commit(conn, sql, params=()):
    """Safe INSERT/UPDATE/DELETE with Transaction management."""
    try:
        with conn.cursor() as cur:
            # SECURITY: params are passed separately
            cur.execute(sql, params)
        conn.commit() # INTEGRITY: Only commit if successful
        return True
    except pymysql.Error as e:
        conn.rollback() # INTEGRITY: Rollback on any error
        QtWidgets.QMessageBox.critical(None, "SQL Error", f"{e}\n\nSQL: {sql}\nParams: {params}")
        return False

# ---------- Sound player ----------
class SoundPlayer:
    def __init__(self):
        self.click = None
        self.splash = None

    def init_sounds(self):
        try:
            from PyQt6.QtMultimedia import QSoundEffect
            if os.path.exists(CLICK_SOUND_FILE):
                self.click = QSoundEffect()
                self.click.setSource(QUrl.fromLocalFile(CLICK_SOUND_FILE))
                self.click.setVolume(0.25)
            if os.path.exists(SPLASH_SOUND_FILE):
                self.splash = QSoundEffect()
                self.splash.setSource(QUrl.fromLocalFile(SPLASH_SOUND_FILE))
                self.splash.setVolume(0.35)
        except Exception:
            pass

    def play_click(self):
        if self.click: self.click.play()

    def play_splash(self):
        if self.splash: self.splash.play()

SOUNDS = None

# ---------- Font loader ----------
def load_custom_font():
    if os.path.exists(CUSTOM_FONT_FILE):
        try:
            id_ = QtGui.QFontDatabase.addApplicationFont(CUSTOM_FONT_FILE)
            fams = QtGui.QFontDatabase.applicationFontFamilies(id_)
            if fams: return fams[0]
        except Exception: pass
    return "Sans"

FONT_FAMILY = None

# ---------- Table model ----------
class DictTableModel(QtCore.QAbstractTableModel):
    def __init__(self, rows=None, parent=None):
        super().__init__(parent)
        self._rows = rows or []
        self._cols = list(self._rows[0].keys()) if self._rows else []

    def rowCount(self, parent=QtCore.QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QtCore.QModelIndex()):
        return len(self._cols)

    def data(self, index, role=QtCore.Qt.ItemDataRole.DisplayRole):
        if not index.isValid(): return None
        if role == QtCore.Qt.ItemDataRole.DisplayRole:
            row = self._rows[index.row()]
            col = self._cols[index.column()]
            val = row.get(col)
            if val is None: return "NULL"
            return str(val)
        return None

    def headerData(self, section, orientation, role=QtCore.Qt.ItemDataRole.DisplayRole):
        if role != QtCore.Qt.ItemDataRole.DisplayRole: return None
        if orientation == Qt.Orientation.Horizontal:
            return self._cols[section] if section < len(self._cols) else ""
        return str(section + 1)

    def update(self, rows):
        self.beginResetModel()
        self._rows = rows or []
        self._cols = list(self._rows[0].keys()) if self._rows else []
        self.endResetModel()

# ---------- Animated button ----------
class AnimatedButton(QtWidgets.QPushButton):
    def __init__(self, text, accent=False, parent=None):
        super().__init__(text, parent)
        self.accent = accent
        self._active = False
        self.setCursor(QtGui.QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMinimumHeight(40)
        self.update_style()
        self.installEventFilter(self)

    def set_active(self, active):
        self._active = active
        self.update_style()

    def update_style(self):
        fam = FONT_FAMILY or "Sans"
        if self._active:
            # Green/Blue gradient for Active
            style = f"""
                QPushButton {{
                    border-radius: 10px;
                    padding: 8px;
                    font-weight: 800;
                    font-family: '{fam}';
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:1, stop:0 #00b894, stop:1 #0984e3);
                    color: white;
                    border: 2px solid rgba(255,255,255,0.4);
                }}
            """
        elif self.accent:
            # Orange/Gold for Actions
            style = f"""
                QPushButton {{
                    border-radius: 10px;
                    padding: 8px;
                    font-weight: 700;
                    font-family: '{fam}';
                    background: qlineargradient(x1:0,y1:0,x2:0,y2:1, stop:0 #ffcf6a, stop:1 #ff9d2f);
                    color: #2b2b2b;
                    border: 2px solid rgba(255,255,255,0.15);
                }}
                QPushButton:pressed {{ background: #e68a00; }}
            """
        else:
            # White/Grey for standard buttons
            style = f"""
                QPushButton {{
                    border-radius: 8px;
                    padding: 8px;
                    font-weight: 600;
                    font-family: '{fam}';
                    background: rgba(255,255,255,0.95);
                    color: #222;
                    border: 1px solid rgba(0,0,0,0.08);
                }}
                QPushButton:pressed {{ background: #ddd; }}
            """
        self.setStyleSheet(style)

    def eventFilter(self, obj, event):
        if event.type() == QtCore.QEvent.Type.Enter:
            if not self._active:
                self.setGraphicsEffect(self._make_glow(12 if self.accent else 6))
                self._animate_geometry_scale(1.03)
            if SOUNDS: SOUNDS.play_click()
        elif event.type() == QtCore.QEvent.Type.Leave:
            if not self._active:
                self.setGraphicsEffect(None)
                self._animate_geometry_scale(1.0)
        return super().eventFilter(obj, event)

    def _make_glow(self, radius):
        eff = QtWidgets.QGraphicsDropShadowEffect()
        eff.setBlurRadius(radius)
        eff.setOffset(0, 0)
        eff.setColor(QtGui.QColor(255, 214, 102, 200))
        return eff

    def _animate_geometry_scale(self, scale_to):
        rect = self.geometry()
        if rect.width() == 0: return
        anim = QPropertyAnimation(self, b"geometry")
        anim.setDuration(120)
        new_w = int(rect.width() * scale_to)
        new_h = int(rect.height() * scale_to)
        center = rect.center()
        new_rect = QtCore.QRect(center.x() - new_w // 2, center.y() - new_h // 2, new_w, new_h)
        anim.setStartValue(rect)
        anim.setEndValue(new_rect)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start(QtCore.QAbstractAnimation.DeletionPolicy.DeleteWhenStopped)

# ---------- Splash ----------
class SplashScreen(QtWidgets.QSplashScreen):
    def __init__(self, pixmap):
        super().__init__(pixmap, Qt.WindowType.FramelessWindowHint)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint)
        self.setEnabled(False)

# ---------- Main window ----------
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.conn = None
        self.query_buttons = []
        self.setWindowTitle(APP_TITLE)
        self.resize(1300, 850)
        self.setWindowIcon(QtGui.QIcon.fromTheme("applications-games"))
        self._init_ui()

    def _init_ui(self):
        central = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout(central)
        layout.setContentsMargins(14,14,14,14)
        layout.setSpacing(12)

        # Left panel
        left = QtWidgets.QFrame()
        left.setMinimumWidth(380)
        left.setMaximumWidth(450)
        left.setStyleSheet("QFrame { background: rgba(10,10,10,0.65); border-radius: 12px; }")
        left_layout = QtWidgets.QVBoxLayout(left)
        left_layout.setContentsMargins(12,12,12,12)
        left_layout.setSpacing(10)

        # Header
        header = QtWidgets.QHBoxLayout()
        logo = QtWidgets.QLabel()
        if os.path.exists(BACKGROUND_IMAGE):
            pix = QtGui.QPixmap(BACKGROUND_IMAGE).scaled(64,64, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            logo.setPixmap(pix)
        logo.setFixedSize(64,64)
        header.addWidget(logo)
        
        title_box = QtWidgets.QVBoxLayout()
        title = QtWidgets.QLabel("Royal Battle")
        title.setStyleSheet(f"font-family: '{FONT_FAMILY}'; font-size:18pt; font-weight:800; color:#ffd966;")
        subtitle = QtWidgets.QLabel("Analysts DB")
        subtitle.setStyleSheet("color:#ddd; font-size:11pt; font-weight:600;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)
        header.addStretch()
        left_layout.addLayout(header)

        # Tabs
        tabs = QtWidgets.QTabWidget()
        tabs.setDocumentMode(True)
        tabs.setStyleSheet(f"QTabBar::tab {{ padding: 8px 16px; font-family: '{FONT_FAMILY}'; font-weight:600; }}")
        
        # Queries Tab
        qtab = QtWidgets.QWidget()
        qlay = QtWidgets.QVBoxLayout(qtab)
        qlay.setSpacing(8)
        queries = [
            (" List All Clans (Find IDs)", self.q_list_clans),
            ("Player Leaderboard", self.q_leaderboard),
            (" Card Encyclopedia", self.q_card_encyclopedia),
            (" Troop Analysis (Stats)", self.q_troop_stats),
            (" Clan War Standings", self.q_clan_tournaments),
            (" Training Sessions", self.q_training_stats),
            (" Player Details (by ID)", self.q_player_details),
            (" Recent Battles (Arena)", self.q_recent_battles)
        ]
        for text, fn in queries:
            b = AnimatedButton(text, accent=False)
            b.clicked.connect(lambda checked, btn=b, func=fn: self.on_query_click(btn, func))
            qlay.addWidget(b)
            self.query_buttons.append(b)
        qlay.addStretch()
        tabs.addTab(qtab, "Data")

        # Updates Tab
        utab = QtWidgets.QWidget()
        ulay = QtWidgets.QVBoxLayout(utab)
        ulay.setSpacing(8)
        updates = [
            (" Insert New Player", self.up_insert_player),
            (" Create New Clan", self.up_create_clan),
            (" Buff/Nerf Troop", self.up_buff_troop),
            (" Register Clan for Tourney", self.up_register_clan_tourney),
            (" Create Tournament", self.up_create_tournament),
            (" Update Battle Outcome", self.up_update_battle_outcome),
            (" Log Battle Event (3NF)", self.up_log_event),
            (" Change Player Clan", self.up_change_clan),
            (" Delete Player", self.up_delete_player),
            ("Delete Battle Record", self.up_delete_battle)
        ]
        for text, fn in updates:
            b = AnimatedButton(text, accent=True)
            b.clicked.connect(fn)
            ulay.addWidget(b)
        ulay.addStretch()
        tabs.addTab(utab, "Actions")

        # Utilities Tab
        util = QtWidgets.QWidget()
        uilay = QtWidgets.QVBoxLayout(util)
        cbtn = AnimatedButton("🔌 Connect / Disconnect")
        cbtn.clicked.connect(self.toggle_connection)
        uilay.addWidget(cbtn)
        cust = AnimatedButton("💻 Custom SQL Console")
        cust.clicked.connect(self.custom_select)
        uilay.addWidget(cust)
        uilay.addStretch()
        exitb = AnimatedButton("Exit Application")
        exitb.setStyleSheet(f"background: #ff4d4d; color: white; font-family: '{FONT_FAMILY}'; border-radius: 8px;")
        exitb.clicked.connect(self.close)
        uilay.addWidget(exitb)
        tabs.addTab(util, "System")

        left_layout.addWidget(tabs)

        # Right panel
        right = QtWidgets.QFrame()
        right.setStyleSheet("QFrame { background: rgba(0,0,0,0.4); border-radius: 12px; }")
        rlay = QtWidgets.QVBoxLayout(right)
        rlay.setContentsMargins(16,16,16,16)
        
        # Top Bar
        top_bar = QtWidgets.QHBoxLayout()
        self.conn_label = QtWidgets.QLabel("Not connected")
        self.conn_label.setStyleSheet("color: #ff6b6b; font-weight:800; font-size: 10pt;")
        
        self.search_bar = QtWidgets.QLineEdit()
        self.search_bar.setPlaceholderText(" Filter results...")
        self.search_bar.setStyleSheet("""
            QLineEdit { 
                padding: 6px 12px; border-radius: 15px; 
                background: rgba(255,255,255,0.9); color: #333; border: none; 
            }
        """)
        self.search_bar.textChanged.connect(self.filter_table)
        
        top_bar.addWidget(self.conn_label)
        top_bar.addStretch()
        top_bar.addWidget(self.search_bar)
        rlay.addLayout(top_bar)

        # Table
        self.table_model = DictTableModel([])
        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.table_model)
        self.proxy_model.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxy_model.setFilterKeyColumn(-1)

        self.table_view = QtWidgets.QTableView()
        self.table_view.setModel(self.proxy_model)
        self.table_view.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        self.table_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table_view.customContextMenuRequested.connect(self.show_context_menu)
        
        self.table_view.setStyleSheet("""
            QTableView {
                background: rgba(245,245,255,0.95);
                border-radius: 10px;
                gridline-color: rgba(0,0,0,0.1);
                selection-background-color: #6a9eff;
                selection-color: white;
            }
            QHeaderView::section { background: #2b3b4b; color: #fff; padding:8px; font-weight:700; border: none; }
            QTableView::item { padding: 4px; }
        """)
        
        # Glow effect
        shadow = QtWidgets.QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setOffset(0,8)
        shadow.setColor(QtGui.QColor(0,0,0,180))
        self.table_view.setGraphicsEffect(shadow)

        rlay.addWidget(self.table_view)

        layout.addWidget(left, stretch=0)
        layout.addWidget(right, stretch=1)

        self.central = central
        self.setCentralWidget(central)
        self._apply_background(BACKGROUND_IMAGE)
        self.setFont(QtGui.QFont(FONT_FAMILY, 10))

    def _apply_background(self, image_path):
        if os.path.exists(image_path):
            pix = QtGui.QPixmap(image_path)
            scaled = pix.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            palette = QtGui.QPalette()
            brush = QtGui.QBrush(scaled)
            brush.setStyle(Qt.BrushStyle.TexturePattern)
            palette.setBrush(QtGui.QPalette.ColorRole.Window, brush)
            self.central.setAutoFillBackground(True)
            self.central.setPalette(palette)
        else:
            self.central.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1a2a6c, stop:0.5 #b21f1f, stop:1 #fdbb2d);")

    def on_query_click(self, clicked_btn, func):
        for btn in self.query_buttons:
            btn.set_active(btn == clicked_btn)
        func()

    def filter_table(self, text):
        self.proxy_model.setFilterFixedString(text)

    def show_context_menu(self, pos):
        menu = QtWidgets.QMenu()
        copy_action = menu.addAction("Copy Cell Value")
        action = menu.exec(self.table_view.viewport().mapToGlobal(pos))
        if action == copy_action:
            index = self.table_view.indexAt(pos)
            if index.isValid():
                val = self.table_view.model().data(index)
                QtWidgets.QApplication.clipboard().setText(val)

    # ---------- Connection ----------
    def toggle_connection(self):
        if self.conn:
            try: self.conn.close()
            except: pass
            self.conn = None
            self.conn_label.setText(" Not connected")
            self.conn_label.setStyleSheet("color: #ff6b6b; font-weight:800;")
            return
        dlg = ConnectionDialog(self)
        if dlg.exec() != QtWidgets.QDialog.DialogCode.Accepted: return
        
        user, pwd, host = dlg.username.text().strip(), dlg.password.text(), dlg.host.text().strip()
        conn = get_conn(user, pwd, host, db=DB_NAME)
        if conn:
            self.conn = conn
            self.conn_label.setText(f" Connected: {user}@{host}")
            self.conn_label.setStyleSheet("color: #55efc4; font-weight:800;")
            if SOUNDS: SOUNDS.play_click()
        else:
            self.conn_label.setText(" Connection Failed")

    def _check_conn(self):
        if not self.conn:
            QtWidgets.QMessageBox.warning(self, "No Connection", "Please connect to the database first.")
            return False
        return True

    # ---------- QUERY FUNCTIONS (ALL PARAMETERIZED) ----------
    def q_list_clans(self):
        if not self._check_conn(): return
        sql = "SELECT clan_id, name, region, member_count FROM clan ORDER BY name;"
        self._run_select(sql)

    def q_leaderboard(self):
        if not self._check_conn(): return
        sql = """
            SELECT p.player_id, p.name, p.trophies, p.win_rate, 
                   p.clan_id, c.name AS clan_name 
            FROM player p 
            LEFT JOIN clan c ON p.clan_id = c.clan_id 
            ORDER BY trophies DESC LIMIT 100;
        """
        self._run_select(sql)

    def q_card_encyclopedia(self):
        if not self._check_conn(): return
        sql = "SELECT card_id, name, rarity, elixir_cost, card_type, unlock_arena, description FROM card ORDER BY rarity, elixir_cost;"
        self._run_select(sql)

    def q_troop_stats(self):
        if not self._check_conn(): return
        sql = """
            SELECT c.name, t.hit_points AS HP, t.damage_per_second AS DPS, 
                   t.targets, t.movement_speed, t.range_tiles
            FROM card c
            JOIN troop t ON c.card_id = t.card_id
            ORDER BY t.hit_points DESC;
        """
        self._run_select(sql)

    def q_clan_tournaments(self):
        if not self._check_conn(): return
        sql = """
            SELECT c.clan_id, c.name AS Clan, t.name AS Tournament, 
                   ct.clan_rank, ct.total_points, t.prize_pool
            FROM clan_tournament ct
            JOIN clan c ON ct.clan_id = c.clan_id
            JOIN tournament t ON ct.tournament_id = t.tournament_id
            ORDER BY t.start_date DESC;
        """
        self._run_select(sql)

    def q_training_stats(self):
        if not self._check_conn(): return
        sql = """
            SELECT p.name AS Player, tg.name AS Training_Ground, 
                   ptg.total_sessions, ptg.skill_improvement_rating
            FROM player_training_ground ptg
            JOIN player p ON ptg.player_id = p.player_id
            JOIN training_ground tg ON ptg.training_ground_id = tg.training_ground_id
            ORDER BY ptg.total_sessions DESC;
        """
        self._run_select(sql)

    def q_player_details(self):
        if not self._check_conn(): return
        pid, ok = QtWidgets.QInputDialog.getText(self, "Player Search", "Enter Player ID:")
        if ok and pid.strip():
            # SAFE: Parameterized
            self._run_select("SELECT * FROM player WHERE player_id=%s", (pid.strip(),))

    def q_recent_battles(self):
        if not self._check_conn(): return
        sql = "SELECT battle_id, arena_name, start_time, outcome, duration FROM battle ORDER BY start_time DESC LIMIT 50;"
        self._run_select(sql)

    def _run_select(self, sql, params=()):
        rows = fetchall(self.conn, sql, params)
        if rows is not None:
            self.table_model.update(rows)
            if SOUNDS: SOUNDS.play_click()

    # ---------- UPDATE FUNCTIONS (ALL PARAMETERIZED) ----------
    def up_insert_player(self):
        if not self._check_conn(): return
        dlg = InsertPlayerDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            clan_id = vals["clan_id"].strip() if vals["clan_id"] else None
            
            sql = """
                INSERT INTO player (player_id, clan_id, name, king_tower_level, trophies, win_rate, wins, losses, is_active, joined_date, highest_trophies, favorite_card)
                VALUES (%s, %s, %s, %s, %s, %s, 0, 0, %s, %s, %s, %s)
            """
            params = (vals["player_id"], clan_id, vals["name"], vals["king_tower_level"], 
                      vals["trophies"], vals["win_rate"], int(vals["is_active"]), date.today(), 
                      vals["trophies"], vals["favorite_card"])
            if execute_commit(self.conn, sql, params):
                QtWidgets.QMessageBox.information(self, "Success", f"Player {vals['name']} added!")
                self._run_select("SELECT * FROM player WHERE player_id=%s", (vals["player_id"],))

    def up_create_clan(self):
        if not self._check_conn(): return
        dlg = CreateClanDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            sql = """
                INSERT INTO clan (clan_id, name, region, description, created_date, member_count, clan_trophies)
                VALUES (%s, %s, %s, %s, CURDATE(), 0, 0)
            """
            if execute_commit(self.conn, sql, (d['id'], d['name'], d['region'], d['desc'])):
                QtWidgets.QMessageBox.information(self, "Success", "Clan Created!")
                self._run_select("SELECT * FROM clan WHERE clan_id=%s", (d['id'],))

    def up_buff_troop(self):
        if not self._check_conn(): return
        dlg = BuffTroopDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            data = dlg.get_data()
            sql = "UPDATE troop SET damage_per_second = %s, hit_points = %s WHERE card_id = %s"
            if execute_commit(self.conn, sql, (data['dps'], data['hp'], data['card_id'])):
                QtWidgets.QMessageBox.information(self, "Success", "Troop stats updated!")
                self._run_select("SELECT * FROM troop WHERE card_id=%s", (data['card_id'],))

    def up_create_tournament(self):
        if not self._check_conn(): return
        dlg = CreateTournamentDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            sql = """
                INSERT INTO tournament (tournament_id, name, start_date, tournament_type, prize_pool, max_participants, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'Upcoming')
            """
            params = (d['id'], d['name'], d['start'], d['type'], d['prize'], d['max'])
            if execute_commit(self.conn, sql, params):
                QtWidgets.QMessageBox.information(self, "Success", "Tournament created!")
                self._run_select("SELECT * FROM tournament WHERE tournament_id=%s", (d['id'],))

    def up_register_clan_tourney(self):
        if not self._check_conn(): return
        cid, ok1 = QtWidgets.QInputDialog.getText(self, "Register Clan", "Enter Clan ID:")
        tid, ok2 = QtWidgets.QInputDialog.getText(self, "Register Clan", "Enter Tournament ID:")
        if ok1 and ok2 and cid and tid:
            sql = "INSERT INTO clan_tournament (clan_id, tournament_id, participation_date, total_points) VALUES (%s, %s, NOW(), 0)"
            if execute_commit(self.conn, sql, (cid.strip(), tid.strip())):
                QtWidgets.QMessageBox.information(self, "Success", "Clan Registered!")
                self.q_clan_tournaments()

    def up_log_event(self):
        if not self._check_conn(): return
        dlg = LogEventDialog(self)
        if dlg.exec() == QtWidgets.QDialog.DialogCode.Accepted:
            d = dlg.get_data()
            sql = """
                INSERT INTO battle_event (battle_id, player_number, event_type, timestamp_in_battle, coordinate_x, coordinate_y, details)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            params = (d['bid'], d['pnum'], d['type'], d['time'], d['x'], d['y'], d['details'])
            if execute_commit(self.conn, sql, params):
                QtWidgets.QMessageBox.information(self, "Success", "Event logged with 3NF coordinates!")
                self._run_select("SELECT * FROM battle_event WHERE battle_id=%s ORDER BY event_id DESC LIMIT 5", (d['bid'],))

    def up_update_battle_outcome(self):
        if not self._check_conn(): return
        bid, ok = QtWidgets.QInputDialog.getText(self, "Update Battle", "Enter Battle ID:")
        if not ok or not bid: return
        
        outcome, ok2 = QtWidgets.QInputDialog.getItem(self, "Outcome", "Select New Outcome:", ["Victory", "Defeat", "Draw"], 0, False)
        if ok2:
            if execute_commit(self.conn, "UPDATE battle SET outcome=%s WHERE battle_id=%s", (outcome, bid.strip())):
                QtWidgets.QMessageBox.information(self, "Success", "Outcome Updated!")
                self._run_select("SELECT * FROM battle WHERE battle_id=%s", (bid.strip(),))

    def up_change_clan(self):
        if not self._check_conn(): return
        pid, ok = QtWidgets.QInputDialog.getText(self, "Player ID", "Enter Player ID:")
        if not ok or not pid: return
        cid, ok = QtWidgets.QInputDialog.getText(self, "New Clan", "Enter Clan ID (or empty for NULL):")
        if not ok: return
        cid = cid.strip() or None
        if execute_commit(self.conn, "UPDATE player SET clan_id=%s WHERE player_id=%s", (cid, pid.strip())):
            QtWidgets.QMessageBox.information(self, "Success", "Clan updated.")
            self._run_select("SELECT player_id, name, clan_id FROM player WHERE player_id=%s", (pid,))

    def up_delete_player(self):
        if not self._check_conn(): return
        pid, ok = QtWidgets.QInputDialog.getText(self, "Delete Player", "Enter Player ID to DELETE:")
        if not ok or not pid: return
        
        confirm = QtWidgets.QMessageBox.question(self, "Confirm Delete", f"Delete player {pid}?", 
                                                 QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No)
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            if execute_commit(self.conn, "DELETE FROM player WHERE player_id=%s", (pid.strip(),)):
                QtWidgets.QMessageBox.information(self, "Success", f"Player {pid} deleted.")
                self.table_model.update([])

    def up_delete_battle(self):
        if not self._check_conn(): return
        bid, ok = QtWidgets.QInputDialog.getText(self, "Battle ID", "Enter Battle ID to delete:")
        if not ok or not bid: return
        if execute_commit(self.conn, "DELETE FROM battle WHERE battle_id=%s", (bid.strip(),)):
            QtWidgets.QMessageBox.information(self, "Success", "Battle record deleted.")
            self.table_model.update([])

    def custom_select(self):
        if not self._check_conn(): return
        q, ok = QtWidgets.QInputDialog.getMultiLineText(self, "SQL Console", "Enter SELECT Query (Use %s for params):")
        if not ok or not q.strip(): return
        
        # Safe param input
        params_str, ok2 = QtWidgets.QInputDialog.getText(self, "Parameters", "Enter params separated by comma (optional):")
        params = tuple(p.strip() for p in params_str.split(',')) if params_str and ok2 else ()
        
        self._run_select(q, params)

# ---------- Dialog Classes ----------
class ConnectionDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Database Connection")
        self.setModal(True)
        self.username = QtWidgets.QLineEdit("root")
        self.password = QtWidgets.QLineEdit("")
        self.password.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.host = QtWidgets.QLineEdit("localhost")
        
        form = QtWidgets.QFormLayout()
        form.addRow("User:", self.username)
        form.addRow("Pass:", self.password)
        form.addRow("Host:", self.host)
        
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

class InsertPlayerDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add New Player")
        self.player_id = QtWidgets.QLineEdit()
        self.name = QtWidgets.QLineEdit()
        self.clan_id = QtWidgets.QLineEdit()
        self.clan_id.setPlaceholderText("Leave empty if no clan")
        self.trophies = QtWidgets.QSpinBox()
        self.trophies.setMaximum(99999)
        self.win_rate = QtWidgets.QDoubleSpinBox()
        self.win_rate.setMaximum(100.0)
        self.king_tower_level = QtWidgets.QSpinBox()
        self.king_tower_level.setRange(1, 14)
        self.is_active = QtWidgets.QCheckBox("Active Player")
        self.is_active.setChecked(True)
        self.favorite_card = QtWidgets.QLineEdit()

        form = QtWidgets.QFormLayout()
        form.addRow("ID (e.g. P999):", self.player_id)
        form.addRow("Name:", self.name)
        form.addRow("Clan ID (Valid ID):", self.clan_id)
        form.addRow("Trophies:", self.trophies)
        form.addRow("Win Rate %:", self.win_rate)
        form.addRow("King Level:", self.king_tower_level)
        form.addRow("Favorite Card ID:", self.favorite_card)
        form.addRow(self.is_active)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def get_values(self):
        return {
            "player_id": self.player_id.text(),
            "name": self.name.text(),
            "clan_id": self.clan_id.text() or None,
            "trophies": self.trophies.value(),
            "win_rate": self.win_rate.value(),
            "king_tower_level": self.king_tower_level.value(),
            "is_active": self.is_active.isChecked(),
            "favorite_card": self.favorite_card.text() or None
        }

class CreateClanDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create New Clan")
        self.cid = QtWidgets.QLineEdit()
        self.name = QtWidgets.QLineEdit()
        self.region = QtWidgets.QLineEdit()
        self.desc = QtWidgets.QLineEdit()
        
        form = QtWidgets.QFormLayout()
        form.addRow("Clan ID (e.g. C099):", self.cid)
        form.addRow("Name:", self.name)
        form.addRow("Region:", self.region)
        form.addRow("Description:", self.desc)
        
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def get_data(self):
        return {'id': self.cid.text(), 'name': self.name.text(), 'region': self.region.text(), 'desc': self.desc.text()}

class BuffTroopDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Balance Change (Troop)")
        self.card_id = QtWidgets.QLineEdit()
        self.new_dps = QtWidgets.QSpinBox()
        self.new_dps.setMaximum(9999)
        self.new_hp = QtWidgets.QSpinBox()
        self.new_hp.setMaximum(9999)
        
        form = QtWidgets.QFormLayout()
        form.addRow("Card ID:", self.card_id)
        form.addRow("New DPS:", self.new_dps)
        form.addRow("New Hitpoints:", self.new_hp)
        
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def get_data(self):
        return {'card_id': self.card_id.text(), 'dps': self.new_dps.value(), 'hp': self.new_hp.value()}

class CreateTournamentDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Tournament")
        self.tid = QtWidgets.QLineEdit()
        self.name = QtWidgets.QLineEdit()
        self.type = QtWidgets.QComboBox()
        self.type.addItems(['Global Tournament', 'Clan War', 'Special Challenge'])
        self.prize = QtWidgets.QDoubleSpinBox()
        self.prize.setMaximum(1000000)
        self.max_p = QtWidgets.QSpinBox()
        self.max_p.setMaximum(1000)
        self.max_p.setValue(50)
        
        form = QtWidgets.QFormLayout()
        form.addRow("ID:", self.tid)
        form.addRow("Name:", self.name)
        form.addRow("Type:", self.type)
        form.addRow("Prize Pool:", self.prize)
        form.addRow("Max Participants:", self.max_p)
        
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def get_data(self):
        return {
            'id': self.tid.text(), 'name': self.name.text(), 
            'type': self.type.currentText(), 'prize': self.prize.value(),
            'max': self.max_p.value(), 'start': datetime.now()
        }

class LogEventDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Log Battle Event (3NF)")
        self.bid = QtWidgets.QLineEdit()
        self.pnum = QtWidgets.QSpinBox()
        self.pnum.setRange(1, 2)
        self.etype = QtWidgets.QComboBox()
        self.etype.addItems(['Card Played', 'Tower Destroyed', 'Spell Cast', 'Troop Deployed'])
        self.time = QtWidgets.QSpinBox()
        self.x = QtWidgets.QDoubleSpinBox()
        self.y = QtWidgets.QDoubleSpinBox()
        self.details = QtWidgets.QLineEdit()
        
        form = QtWidgets.QFormLayout()
        form.addRow("Battle ID:", self.bid)
        form.addRow("Player Num:", self.pnum)
        form.addRow("Event Type:", self.etype)
        form.addRow("Time (sec):", self.time)
        form.addRow("Coord X:", self.x)
        form.addRow("Coord Y:", self.y)
        form.addRow("Details:", self.details)
        
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        
        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def get_data(self):
        return {
            'bid': self.bid.text(), 'pnum': self.pnum.value(),
            'type': self.etype.currentText(), 'time': self.time.value(),
            'x': self.x.value(), 'y': self.y.value(), 'details': self.details.text()
        }

# ---------- Entrypoint ----------
def main():
    app = QtWidgets.QApplication(sys.argv)
    global FONT_FAMILY, SOUNDS
    FONT_FAMILY = load_custom_font()
    SOUNDS = SoundPlayer()
    SOUNDS.init_sounds()
    app.setFont(QtGui.QFont(FONT_FAMILY, 10))

    if os.path.exists(BACKGROUND_IMAGE):
        sp = QtGui.QPixmap(BACKGROUND_IMAGE).scaled(900,500, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
    else:
        sp = QtGui.QPixmap(900,500)
        sp.fill(QtGui.QColor("#0d3b5f"))
    
    splash = SplashScreen(sp)
    splash.show()
    if SOUNDS: SOUNDS.play_splash()

    w = MainWindow()
    QtCore.QTimer.singleShot(1500, lambda: (splash.close(), w.show()))
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
