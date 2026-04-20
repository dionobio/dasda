"""
Video Translator Tool - Main GUI Application (v2.0 - Fixed + Modern UI)
"""

import sys
import os
import threading

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QProgressBar,
    QComboBox, QSpinBox, QCheckBox, QFileDialog, QTabWidget,
    QGroupBox, QFormLayout, QMessageBox, QFrame, QSlider,
    QDoubleSpinBox, QListWidget, QListWidgetItem, QSizePolicy,
)
from PyQt5.QtCore import Qt, pyqtSignal, QObject, QUrl
from PyQt5.QtGui import QFont, QColor, QPalette
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtMultimediaWidgets import QVideoWidget

from config import load_config, save_config


class WorkerSignals(QObject):
    progress          = pyqtSignal(str)
    status            = pyqtSignal(str)
    finished          = pyqtSignal(str)
    error             = pyqtSignal(str)
    editor_log_signal = pyqtSignal(str)   # thread-safe editor log
    editor_load_signal = pyqtSignal(str)  # thread-safe: load result into player


DARK_STYLE = """
QMainWindow, QWidget { background:#0f1117; color:#e2e8f0;
    font-family:"Segoe UI","SF Pro Display",Arial; font-size:13px; }

QTabWidget::pane { border:1px solid #2d3748; border-radius:8px;
    background:#1a1f2e; top:-1px; }
QTabBar::tab { background:#1a1f2e; color:#718096; padding:10px 22px;
    border:1px solid transparent; border-bottom:none;
    border-radius:6px 6px 0 0; font-weight:500; margin-right:2px; }
QTabBar::tab:selected { background:#2d3748; color:#e2e8f0; border-color:#2d3748; }
QTabBar::tab:hover:!selected { background:#232938; color:#a0aec0; }

QGroupBox { font-weight:600; font-size:12px; letter-spacing:0.5px;
    color:#a0aec0; border:1px solid #2d3748; border-radius:8px;
    margin-top:14px; padding-top:18px; background:#1a1f2e; }
QGroupBox::title { subcontrol-origin:margin; left:12px;
    padding:0 6px; background:#0f1117; border-radius:3px; }

QPushButton { padding:7px 18px; border-radius:6px; border:1px solid #2d3748;
    background:#2d3748; color:#e2e8f0; font-weight:500; }
QPushButton:hover { background:#3a4a63; border-color:#4a5568; }
QPushButton:pressed { background:#2a3550; }
QPushButton:disabled { background:#1a1f2e; color:#4a5568; border-color:#1a1f2e; }

QPushButton#btn_primary { background:#3b82f6; border-color:#3b82f6;
    color:white; font-weight:600; }
QPushButton#btn_primary:hover { background:#2563eb; }
QPushButton#btn_primary:disabled { background:#1a1f2e; color:#4a5568; border-color:#1a1f2e; }

QPushButton#btn_success { background:#10b981; border-color:#10b981;
    color:white; font-weight:700; font-size:13px; }
QPushButton#btn_success:hover { background:#059669; }
QPushButton#btn_success:disabled { background:#1a1f2e; color:#4a5568; border-color:#1a1f2e; }

QPushButton#btn_step { background:#1e293b; border:1px solid #334155;
    color:#94a3b8; font-weight:600; padding:9px 12px; border-radius:6px; }
QPushButton#btn_step:enabled { background:#1e3a5f; border-color:#3b82f6; color:#93c5fd; }
QPushButton#btn_step:hover:enabled { background:#1e4a7a; }

QLineEdit { padding:7px 10px; border:1px solid #2d3748; border-radius:6px;
    background:#0f1117; color:#e2e8f0; }
QLineEdit:focus { border-color:#3b82f6; }
QLineEdit:read-only { background:#151b27; color:#718096; }

QTextEdit { border:1px solid #2d3748; border-radius:6px; background:#0a0d14;
    color:#7dd3fc; font-family:"Cascadia Code","Consolas","Courier New",monospace;
    font-size:12px; }

QComboBox { padding:6px 10px; border:1px solid #2d3748; border-radius:6px;
    background:#0f1117; color:#e2e8f0; }
QComboBox:focus { border-color:#3b82f6; }
QComboBox QAbstractItemView { background:#1a1f2e; border:1px solid #2d3748;
    color:#e2e8f0; selection-background-color:#2d4a7a; }

QSpinBox, QDoubleSpinBox { padding:6px 8px; border:1px solid #2d3748;
    border-radius:6px; background:#0f1117; color:#e2e8f0; }

QCheckBox { spacing:8px; color:#a0aec0; }
QCheckBox::indicator { width:16px; height:16px; border-radius:4px;
    border:1px solid #4a5568; background:#0f1117; }
QCheckBox::indicator:checked { background:#3b82f6; border-color:#3b82f6; }

QSlider::groove:horizontal { height:4px; background:#2d3748; border-radius:2px; }
QSlider::handle:horizontal { width:14px; height:14px; margin:-5px 0;
    border-radius:7px; background:#3b82f6; }
QSlider::sub-page:horizontal { background:#3b82f6; border-radius:2px; }

QProgressBar { border:1px solid #2d3748; border-radius:4px; background:#0f1117;
    text-align:center; height:6px; font-size:0px; }
QProgressBar::chunk { background:qlineargradient(x1:0,y1:0,x2:1,y2:0,
    stop:0 #3b82f6,stop:1 #10b981); border-radius:4px; }

QListWidget { background:#0f1117; border:1px solid #2d3748;
    border-radius:6px; color:#e2e8f0; }
QListWidget::item:selected { background:#2d4a7a; border-radius:4px; }
QListWidget::item:hover { background:#1e293b; }

QScrollBar:vertical { background:#0f1117; width:8px; border-radius:4px; }
QScrollBar::handle:vertical { background:#2d3748; border-radius:4px; min-height:20px; }
QScrollBar::handle:vertical:hover { background:#4a5568; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }

QStatusBar { background:#0a0d14; color:#718096;
    border-top:1px solid #1a1f2e; font-size:12px; }
QVideoWidget { background:#000; border-radius:6px; }
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = load_config()
        self.signals = WorkerSignals()
        self.current_video_path  = None
        self.current_segments    = None
        self.current_audio_files = None
        self._setup_ui()
        self._connect_signals()

    # ── Setup ─────────────────────────────────────────────────────────────────

    def _setup_ui(self):
        self.setWindowTitle("Video Translator Tool")
        self.setMinimumSize(920, 720)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(16, 14, 16, 10)
        root.setSpacing(10)

        # Header
        header = QWidget()
        hl = QHBoxLayout(header)
        hl.setContentsMargins(0, 0, 0, 0)
        brand = QLabel("🎬  Video Translator")
        brand.setStyleSheet("font-size:20px;font-weight:700;color:#e2e8f0;letter-spacing:-0.5px;")
        hl.addWidget(brand)
        hl.addStretch()
        badge = QLabel("FFmpeg · OpenAI · Edge TTS · FPT.AI")
        badge.setStyleSheet("color:#4a5568;font-size:11px;")
        hl.addWidget(badge)
        root.addWidget(header)

        div = QFrame(); div.setFrameShape(QFrame.HLine)
        div.setStyleSheet("color:#1e293b;"); root.addWidget(div)

        tabs = QTabWidget()
        tabs.addTab(self._create_main_tab(),     "⚙  Xử Lý Video")
        tabs.addTab(self._create_editor_tab(),   "✂  Chỉnh Sửa")
        tabs.addTab(self._create_settings_tab(), "🔧  Cài Đặt")
        root.addWidget(tabs)

        log_group = QGroupBox("Nhật Ký")
        ll = QVBoxLayout(log_group)
        ll.setContentsMargins(10, 14, 10, 10)
        ll.setSpacing(5)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(6)
        ll.addWidget(self.progress_bar)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFixedHeight(130)
        self.log_text.setPlaceholderText("Nhật ký hoạt động...")
        ll.addWidget(self.log_text)
        root.addWidget(log_group)

        self.statusBar().showMessage("Sẵn sàng")

    # ── Main tab ──────────────────────────────────────────────────────────────

    def _create_main_tab(self):
        tab = QWidget()
        lay = QVBoxLayout(tab)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)

        def lbl(t):
            l = QLabel(t); l.setStyleSheet("color:#718096;font-size:11px;"); return l

        # Source
        sg = QGroupBox("Nguồn Video")
        sl = QVBoxLayout(sg); sl.setSpacing(8)

        ur = QHBoxLayout()
        ul = QLabel("URL"); ul.setFixedWidth(36); ul.setStyleSheet("color:#718096;font-size:11px;font-weight:600;")
        ur.addWidget(ul)
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Dán link Douyin / RedNote / TikTok / Bilibili / YouTube ...")
        ur.addWidget(self.url_input)
        self.btn_download = QPushButton("  Tải Video")
        self.btn_download.setObjectName("btn_primary"); self.btn_download.setFixedWidth(120)
        ur.addWidget(self.btn_download)
        sl.addLayout(ur)

        fr = QHBoxLayout()
        fl = QLabel("File"); fl.setFixedWidth(36); fl.setStyleSheet("color:#718096;font-size:11px;font-weight:600;")
        fr.addWidget(fl)
        self.file_path_input = QLineEdit()
        self.file_path_input.setPlaceholderText("Hoặc chọn file video từ máy tính...")
        self.file_path_input.setReadOnly(True); fr.addWidget(self.file_path_input)
        self.btn_browse = QPushButton("  Chọn File"); self.btn_browse.setFixedWidth(120)
        fr.addWidget(self.btn_browse)
        sl.addLayout(fr)
        lay.addWidget(sg)

        # Options
        og = QGroupBox("Tuỳ Chọn Xử Lý")
        ol = QVBoxLayout(og); ol.setSpacing(8)

        r1 = QHBoxLayout(); r1.setSpacing(8)
        r1.addWidget(lbl("Whisper:"))
        self.whisper_mode_combo = QComboBox()
        self.whisper_mode_combo.addItems(["API (cloud, không cần torch)", "Local (cần cài torch)"])
        self.whisper_mode_combo.setCurrentText(self.config.get("whisper_mode","API (cloud, không cần torch)"))
        self.whisper_mode_combo.currentTextChanged.connect(self._on_whisper_mode_changed)
        r1.addWidget(self.whisper_mode_combo)
        r1.addWidget(lbl("Model:"))
        self.whisper_combo = QComboBox(); self._update_whisper_model_options(); r1.addWidget(self.whisper_combo)
        r1.addWidget(lbl("TTS:"))
        self.tts_provider_combo = QComboBox()
        self.tts_provider_combo.addItems(["OpenAI (trả phí)","Google (miễn phí)","Edge (miễn phí)","FPT.AI (miễn phí, chuyên Việt)"])
        self.tts_provider_combo.setCurrentText(self.config.get("tts_provider","Edge (miễn phí)"))
        self.tts_provider_combo.currentTextChanged.connect(self._on_tts_provider_changed)
        r1.addWidget(self.tts_provider_combo)
        r1.addWidget(lbl("Giọng:"))
        self.voice_combo = QComboBox(); r1.addWidget(self.voice_combo)
        r1.addWidget(lbl("Tốc độ:"))
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["Chậm","Bình thường","Nhanh"])
        saved_speed = self.config.get("tts_speed","normal")
        self.speed_combo.setCurrentText({"slow":"Chậm","normal":"Bình thường","fast":"Nhanh"}.get(saved_speed,"Bình thường"))
        r1.addWidget(self.speed_combo)
        self._update_voice_options(); self._update_speed_visibility()
        ol.addLayout(r1)

        r2 = QHBoxLayout(); r2.setSpacing(12)
        self.keep_audio_check = QCheckBox("Giữ âm thanh gốc (nhỏ tiếng)"); r2.addWidget(self.keep_audio_check)
        r2.addWidget(lbl("Font size:"))
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(12,60); self.font_size_spin.setValue(self.config.get("subtitle_font_size",24))
        self.font_size_spin.setFixedWidth(70); r2.addWidget(self.font_size_spin)
        r2.addWidget(lbl("Vị trí phụ đề:"))
        self.sub_position_spin = QSpinBox()
        self.sub_position_spin.setRange(0,90); self.sub_position_spin.setValue(self.config.get("subtitle_position",35))
        self.sub_position_spin.setSuffix("% đáy"); self.sub_position_spin.setFixedWidth(85)
        self.sub_position_spin.setToolTip("0%=sát đáy | 35%=TikTok/Douyin | 50%=giữa")
        r2.addWidget(self.sub_position_spin); r2.addStretch()
        ol.addLayout(r2)
        lay.addWidget(og)

        # Steps
        stg = QGroupBox("Quy Trình Xử Lý")
        stl = QVBoxLayout(stg); stl.setSpacing(8)

        br = QHBoxLayout(); br.setSpacing(6)
        self.btn_extract = QPushButton("1  ·  Trích Phụ Đề"); self.btn_extract.setObjectName("btn_step"); self.btn_extract.setEnabled(False); br.addWidget(self.btn_extract)
        arr = QLabel("→"); arr.setAlignment(Qt.AlignCenter); arr.setStyleSheet("color:#2d3748;font-size:16px;"); arr.setFixedWidth(22); br.addWidget(arr)
        self.btn_translate = QPushButton("2  ·  Dịch Tiếng Việt"); self.btn_translate.setObjectName("btn_step"); self.btn_translate.setEnabled(False); br.addWidget(self.btn_translate)
        arr2 = QLabel("→"); arr2.setAlignment(Qt.AlignCenter); arr2.setStyleSheet("color:#2d3748;font-size:16px;"); arr2.setFixedWidth(22); br.addWidget(arr2)
        self.btn_tts = QPushButton("3  ·  Tạo Giọng Đọc"); self.btn_tts.setObjectName("btn_step"); self.btn_tts.setEnabled(False); br.addWidget(self.btn_tts)
        arr3 = QLabel("→"); arr3.setAlignment(Qt.AlignCenter); arr3.setStyleSheet("color:#2d3748;font-size:16px;"); arr3.setFixedWidth(22); br.addWidget(arr3)
        self.btn_export = QPushButton("4  ·  Xuất Video"); self.btn_export.setObjectName("btn_step"); self.btn_export.setEnabled(False); br.addWidget(self.btn_export)
        stl.addLayout(br)

        self.btn_all = QPushButton("⚡   XỬ LÝ TẤT CẢ  —  Tự động từ đầu đến cuối")
        self.btn_all.setObjectName("btn_success"); self.btn_all.setMinimumHeight(44); self.btn_all.setEnabled(False)
        stl.addWidget(self.btn_all)
        lay.addWidget(stg)
        lay.addStretch()
        return tab

    # ── Editor tab ────────────────────────────────────────────────────────────

    def _create_editor_tab(self):
        tab = QWidget()
        lay = QVBoxLayout(tab); lay.setContentsMargins(12,12,12,12); lay.setSpacing(10)

        def lbl(t, w=None):
            l = QLabel(t); l.setStyleSheet("color:#a0aec0;font-size:11px;")
            if w: l.setFixedWidth(w)
            return l

        # Source
        sg = QGroupBox("Video Nguồn"); sl = QHBoxLayout(sg)
        self.editor_file_input = QLineEdit()
        self.editor_file_input.setPlaceholderText("Chọn video để chỉnh sửa...")
        self.editor_file_input.setReadOnly(True); sl.addWidget(self.editor_file_input)
        bb = QPushButton("Chọn File"); bb.setFixedWidth(100); bb.clicked.connect(self._editor_browse_file); sl.addWidget(bb)
        bc = QPushButton("Dùng video hiện tại"); bc.setFixedWidth(150); bc.clicked.connect(self._editor_use_current_video); sl.addWidget(bc)
        lay.addWidget(sg)

        # Preview
        pg = QGroupBox("Xem Trước"); pl = QVBoxLayout(pg); pl.setSpacing(6)
        self.video_widget = QVideoWidget()
        self.video_widget.setMinimumHeight(170)
        self.video_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        pl.addWidget(self.video_widget)
        # FIX: Use VideoSurface mode + connect error signal
        self.media_player = QMediaPlayer(None, QMediaPlayer.VideoSurface)
        self.media_player.setVideoOutput(self.video_widget)
        self.media_player.error.connect(self._on_media_error)

        cr = QHBoxLayout()
        self.btn_play = QPushButton("▶  Play"); self.btn_play.setFixedWidth(80); self.btn_play.clicked.connect(self._editor_play_pause); cr.addWidget(self.btn_play)
        self.btn_stop = QPushButton("⏹  Stop"); self.btn_stop.setFixedWidth(80); self.btn_stop.clicked.connect(self._editor_stop); cr.addWidget(self.btn_stop)
        self.editor_seek_slider = QSlider(Qt.Horizontal); self.editor_seek_slider.setRange(0,0); self.editor_seek_slider.sliderMoved.connect(self._editor_seek); cr.addWidget(self.editor_seek_slider)
        self.editor_time_label = QLabel("00:00 / 00:00"); self.editor_time_label.setFixedWidth(110); self.editor_time_label.setStyleSheet("color:#718096;font-size:11px;"); cr.addWidget(self.editor_time_label)
        pl.addLayout(cr)
        self.media_player.positionChanged.connect(self._editor_position_changed)
        self.media_player.durationChanged.connect(self._editor_duration_changed)
        lay.addWidget(pg)

        # Tools
        tg = QGroupBox("Công Cụ Chỉnh Sửa"); tl = QVBoxLayout(tg); tl.setSpacing(9)

        # Trim
        tr = QHBoxLayout()
        tr.addWidget(lbl("✂  Cắt:", 54)); tr.addWidget(lbl("Từ"))
        self.trim_start_spin = QDoubleSpinBox(); self.trim_start_spin.setRange(0,99999); self.trim_start_spin.setDecimals(1); self.trim_start_spin.setSuffix("s"); self.trim_start_spin.setFixedWidth(88); tr.addWidget(self.trim_start_spin)
        tr.addWidget(lbl("Đến"))
        self.trim_end_spin = QDoubleSpinBox(); self.trim_end_spin.setRange(0,99999); self.trim_end_spin.setDecimals(1); self.trim_end_spin.setSuffix("s"); self.trim_end_spin.setFixedWidth(88); tr.addWidget(self.trim_end_spin)
        self.btn_set_start = QPushButton("← Đầu"); self.btn_set_start.setFixedWidth(76); self.btn_set_start.clicked.connect(lambda: self.trim_start_spin.setValue(self.media_player.position()/1000.0)); tr.addWidget(self.btn_set_start)
        self.btn_set_end = QPushButton("→ Cuối"); self.btn_set_end.setFixedWidth(76); self.btn_set_end.clicked.connect(lambda: self.trim_end_spin.setValue(self.media_player.position()/1000.0)); tr.addWidget(self.btn_set_end)
        self.btn_trim = QPushButton("Cắt"); self.btn_trim.setObjectName("btn_primary"); self.btn_trim.setFixedWidth(60); self.btn_trim.clicked.connect(self._editor_trim); tr.addWidget(self.btn_trim)
        tr.addStretch(); tl.addLayout(tr)

        # Speed + Crop
        scr = QHBoxLayout()
        scr.addWidget(lbl("⏩  Tốc độ:", 72))
        self.editor_speed_spin = QDoubleSpinBox(); self.editor_speed_spin.setRange(0.25,4.0); self.editor_speed_spin.setDecimals(2); self.editor_speed_spin.setSingleStep(0.25); self.editor_speed_spin.setValue(1.0); self.editor_speed_spin.setSuffix("x"); self.editor_speed_spin.setFixedWidth(80); scr.addWidget(self.editor_speed_spin)
        self.btn_speed = QPushButton("Áp dụng"); self.btn_speed.setObjectName("btn_primary"); self.btn_speed.setFixedWidth(80); self.btn_speed.clicked.connect(self._editor_change_speed); scr.addWidget(self.btn_speed)
        scr.addWidget(QLabel("  "))
        scr.addWidget(lbl("⬛  Tỷ lệ:", 66))
        self.crop_ratio_combo = QComboBox(); self.crop_ratio_combo.addItems(["9:16 (TikTok)","16:9 (YouTube)","1:1 (Instagram)","4:3"]); self.crop_ratio_combo.setFixedWidth(148); scr.addWidget(self.crop_ratio_combo)
        self.btn_crop = QPushButton("Crop"); self.btn_crop.setObjectName("btn_primary"); self.btn_crop.setFixedWidth(60); self.btn_crop.clicked.connect(self._editor_crop); scr.addWidget(self.btn_crop)
        scr.addStretch(); tl.addLayout(scr)

        # Music
        mr = QHBoxLayout()
        mr.addWidget(lbl("🎵  Nhạc:", 60))
        self.music_file_input = QLineEdit(); self.music_file_input.setPlaceholderText("Chọn file nhạc (mp3, wav, m4a...)"); self.music_file_input.setReadOnly(True); mr.addWidget(self.music_file_input)
        bmb = QPushButton("Chọn"); bmb.setFixedWidth(56); bmb.clicked.connect(self._editor_browse_music); mr.addWidget(bmb)
        mr.addWidget(lbl("Vol:"))
        self.music_vol_spin = QDoubleSpinBox(); self.music_vol_spin.setRange(0.0,1.0); self.music_vol_spin.setDecimals(2); self.music_vol_spin.setSingleStep(0.05); self.music_vol_spin.setValue(0.3); self.music_vol_spin.setFixedWidth(66); mr.addWidget(self.music_vol_spin)
        self.music_keep_original = QCheckBox("Giữ gốc"); self.music_keep_original.setChecked(True); mr.addWidget(self.music_keep_original)
        self.btn_add_music = QPushButton("Thêm nhạc"); self.btn_add_music.setObjectName("btn_primary"); self.btn_add_music.setFixedWidth(86); self.btn_add_music.clicked.connect(self._editor_add_music); mr.addWidget(self.btn_add_music)
        tl.addLayout(mr)

        # Watermark
        wr = QHBoxLayout()
        wr.addWidget(lbl("🖼  Logo:", 60))
        self.watermark_file_input = QLineEdit(); self.watermark_file_input.setPlaceholderText("Chọn ảnh logo (png, jpg...)"); self.watermark_file_input.setReadOnly(True); wr.addWidget(self.watermark_file_input)
        bwb = QPushButton("Chọn"); bwb.setFixedWidth(56); bwb.clicked.connect(self._editor_browse_watermark); wr.addWidget(bwb)
        wr.addWidget(lbl("Vị trí:"))
        self.wm_position_combo = QComboBox(); self.wm_position_combo.addItems(["Trên phải","Trên trái","Dưới phải","Dưới trái","Giữa"]); self.wm_position_combo.setFixedWidth(94); wr.addWidget(self.wm_position_combo)
        wr.addWidget(lbl("Opacity:"))
        self.wm_opacity_spin = QDoubleSpinBox(); self.wm_opacity_spin.setRange(0.1,1.0); self.wm_opacity_spin.setDecimals(1); self.wm_opacity_spin.setValue(0.7); self.wm_opacity_spin.setFixedWidth(58); wr.addWidget(self.wm_opacity_spin)
        wr.addWidget(lbl("Size:"))
        self.wm_scale_spin = QDoubleSpinBox(); self.wm_scale_spin.setRange(0.05,0.5); self.wm_scale_spin.setDecimals(2); self.wm_scale_spin.setSingleStep(0.05); self.wm_scale_spin.setValue(0.15); self.wm_scale_spin.setFixedWidth(58); wr.addWidget(self.wm_scale_spin)
        self.btn_add_wm = QPushButton("Thêm logo"); self.btn_add_wm.setObjectName("btn_primary"); self.btn_add_wm.setFixedWidth(86); self.btn_add_wm.clicked.connect(self._editor_add_watermark); wr.addWidget(self.btn_add_wm)
        tl.addLayout(wr)

        # Concat
        concr = QHBoxLayout()
        concr.addWidget(lbl("🔗  Ghép:", 60))
        self.concat_list = QListWidget(); self.concat_list.setMaximumHeight(50); concr.addWidget(self.concat_list)
        cbc = QVBoxLayout(); cbc.setSpacing(2)
        bca = QPushButton("+"); bca.setFixedWidth(26); bca.clicked.connect(self._editor_concat_add); cbc.addWidget(bca)
        bcr = QPushButton("−"); bcr.setFixedWidth(26); bcr.clicked.connect(self._editor_concat_remove); cbc.addWidget(bcr)
        concr.addLayout(cbc)
        self.btn_concat = QPushButton("Ghép video"); self.btn_concat.setObjectName("btn_primary"); self.btn_concat.setFixedWidth(94); self.btn_concat.clicked.connect(self._editor_concat); concr.addWidget(self.btn_concat)
        tl.addLayout(concr)
        lay.addWidget(tg)

        self.editor_log = QTextEdit(); self.editor_log.setReadOnly(True); self.editor_log.setFixedHeight(68)
        self.editor_log.setPlaceholderText("Kết quả thao tác...")
        lay.addWidget(self.editor_log)
        return tab

    # ── Settings tab ──────────────────────────────────────────────────────────

    def _create_settings_tab(self):
        tab = QWidget()
        lay = QVBoxLayout(tab); lay.setContentsMargins(12,12,12,12); lay.setSpacing(10)

        ag = QGroupBox("API & Kết Nối")
        form = QFormLayout(ag); form.setLabelAlignment(Qt.AlignRight); form.setSpacing(8); form.setContentsMargins(12,16,12,12)

        self.api_key_input = QLineEdit(); self.api_key_input.setEchoMode(QLineEdit.Password)
        self.api_key_input.setText(self.config.get("openai_api_key","")); self.api_key_input.setPlaceholderText("sk-...")
        form.addRow("OpenAI API Key:", self.api_key_input)

        self.fpt_api_key_input = QLineEdit(); self.fpt_api_key_input.setEchoMode(QLineEdit.Password)
        self.fpt_api_key_input.setText(self.config.get("fpt_api_key","")); self.fpt_api_key_input.setPlaceholderText("FPT.AI API Key — https://fpt.ai/tts")
        form.addRow("FPT.AI API Key:", self.fpt_api_key_input)

        self.base_url_input = QLineEdit(); self.base_url_input.setText(self.config.get("openai_base_url",""))
        self.base_url_input.setPlaceholderText("Để trống = OpenAI chính hãng  |  hoặc URL proxy")
        form.addRow("API Base URL:", self.base_url_input)

        self.model_combo = QComboBox(); self.model_combo.addItems(["gpt-4o-mini","gpt-4o","gpt-4.1-mini","gpt-4.1-nano"])
        self.model_combo.setCurrentText(self.config.get("openai_model","gpt-4o-mini"))
        form.addRow("Translation Model:", self.model_combo)

        self.tts_model_combo = QComboBox(); self.tts_model_combo.addItems(["tts-1","tts-1-hd"])
        self.tts_model_combo.setCurrentText(self.config.get("tts_model","tts-1"))
        form.addRow("TTS Model (OpenAI):", self.tts_model_combo)

        or_ = QHBoxLayout()
        self.output_dir_input = QLineEdit(); self.output_dir_input.setText(self.config.get("output_dir",""))
        self.output_dir_input.setPlaceholderText("Thư mục lưu video...")
        or_.addWidget(self.output_dir_input)
        bob = QPushButton("Browse"); bob.setFixedWidth(78); bob.clicked.connect(self._browse_output_dir); or_.addWidget(bob)
        form.addRow("Output Directory:", or_)
        lay.addWidget(ag)

        bs = QPushButton("  💾  Lưu Cài Đặt"); bs.setObjectName("btn_success"); bs.setMinimumHeight(40); bs.clicked.connect(self._save_settings)
        lay.addWidget(bs); lay.addStretch()
        return tab

    # ── Signal wiring ─────────────────────────────────────────────────────────

    def _connect_signals(self):
        self.btn_download.clicked.connect(self._on_download)
        self.btn_browse.clicked.connect(self._on_browse_file)
        self.btn_extract.clicked.connect(self._on_extract)
        self.btn_translate.clicked.connect(self._on_translate)
        self.btn_tts.clicked.connect(self._on_tts)
        self.btn_export.clicked.connect(self._on_export)
        self.btn_all.clicked.connect(self._on_process_all)

        self.signals.progress.connect(self._log)
        self.signals.status.connect(self._update_status)
        self.signals.finished.connect(self._on_task_finished)
        self.signals.error.connect(self._on_error)
        # FIX: thread-safe editor updates
        self.signals.editor_log_signal.connect(self._editor_log_msg)
        self.signals.editor_load_signal.connect(self._editor_load_result)

    # ── Logging ───────────────────────────────────────────────────────────────

    def _log(self, msg):
        self.log_text.append(msg)
        self.log_text.verticalScrollBar().setValue(self.log_text.verticalScrollBar().maximum())

    def _update_status(self, msg): self.statusBar().showMessage(msg)

    def _set_busy(self, busy):
        self.progress_bar.setVisible(busy)
        self.btn_download.setEnabled(not busy)
        self.btn_browse.setEnabled(not busy)
        if not busy: self._update_button_states()

    def _update_button_states(self):
        hv = self.current_video_path is not None
        hs = self.current_segments is not None
        ht = hs and len(self.current_segments)>0 and "translated_text" in self.current_segments[0]
        ha = self.current_audio_files is not None
        self.btn_extract.setEnabled(hv); self.btn_translate.setEnabled(hs)
        self.btn_tts.setEnabled(ht); self.btn_export.setEnabled(ha); self.btn_all.setEnabled(hv)

    # ── Media player ──────────────────────────────────────────────────────────

    def _on_media_error(self, error):
        """FIX: Handle DirectShow error 0x80040266 gracefully instead of crashing."""
        if error != QMediaPlayer.NoError:
            err_str = self.media_player.errorString()
            self._editor_log_msg(
                f"⚠ Preview không khả dụng ({err_str}).\n"
                "  Chức năng chỉnh sửa FFmpeg vẫn hoạt động bình thường.\n"
                "  Để xem preview, hãy cài K-Lite Codec Pack hoặc dùng VLC riêng."
            )

    # ── Editor helpers (main-thread only) ─────────────────────────────────────

    def _editor_log_msg(self, msg):
        self.editor_log.append(msg)
        self.editor_log.verticalScrollBar().setValue(self.editor_log.verticalScrollBar().maximum())

    def _editor_load_result(self, path):
        """FIX: Called via signal from worker — runs on main thread safely."""
        if path and os.path.exists(path):
            self.editor_file_input.setText(path)
            self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(path)))
            self.media_player.pause()

    def _editor_browse_file(self):
        path, _ = QFileDialog.getOpenFileName(self,"Chọn Video chỉnh sửa","","Video Files (*.mp4 *.mkv *.avi *.mov *.webm *.flv);;All Files (*)")
        if path: self.editor_file_input.setText(path); self._editor_load_video(path)

    def _editor_use_current_video(self):
        if self.current_video_path and os.path.exists(self.current_video_path):
            self.editor_file_input.setText(self.current_video_path); self._editor_load_video(self.current_video_path)
        else:
            QMessageBox.warning(self,"Lỗi","Chưa có video nào được tải/chọn ở tab Xử lý.")

    def _editor_load_video(self, path):
        """Call only from main thread."""
        self.media_player.setMedia(QMediaContent(QUrl.fromLocalFile(path)))
        self.media_player.pause()
        self._editor_log_msg(f"Đã tải: {os.path.basename(path)}")
        try:
            from video_editor import VideoEditor
            info = VideoEditor().get_video_info(path)
            self._editor_log_msg(f"  {info['width']}×{info['height']}  {info['duration']:.1f}s  {info['fps']}fps")
            self.trim_end_spin.setValue(info["duration"])
        except Exception as e:
            self._editor_log_msg(f"  ⚠ Lỗi đọc thông tin: {e}")

    def _editor_play_pause(self):
        if self.media_player.state() == QMediaPlayer.PlayingState:
            self.media_player.pause(); self.btn_play.setText("▶  Play")
        else:
            self.media_player.play(); self.btn_play.setText("⏸  Pause")

    def _editor_stop(self): self.media_player.stop(); self.btn_play.setText("▶  Play")
    def _editor_seek(self, pos): self.media_player.setPosition(pos)

    def _editor_position_changed(self, pos):
        self.editor_seek_slider.setValue(pos)
        self.editor_time_label.setText(f"{self._fmt(pos)} / {self._fmt(self.media_player.duration())}")

    def _editor_duration_changed(self, dur): self.editor_seek_slider.setRange(0, dur)
    def _fmt(self, ms): s=ms//1000; return f"{s//60:02d}:{s%60:02d}"

    def _get_editor_video_path(self):
        path = self.editor_file_input.text().strip()
        if not path or not os.path.exists(path):
            QMessageBox.warning(self,"Lỗi","Vui lòng chọn video trước."); return None
        return path

    def _get_editor_output_path(self, input_path, suffix):
        """FIX: Safe output_dir resolution — never crashes if settings tab not visited."""
        output_dir = ""
        try: output_dir = self.output_dir_input.text().strip()
        except Exception: pass
        if not output_dir: output_dir = self.config.get("output_dir","")
        if not output_dir: output_dir = os.path.join(os.path.expanduser("~"),"VideoTranslator_Output")
        os.makedirs(output_dir, exist_ok=True)
        base = os.path.splitext(os.path.basename(input_path))[0]
        return os.path.join(output_dir, f"{base}_{suffix}.mp4")

    # ── Editor actions ────────────────────────────────────────────────────────

    def _editor_trim(self):
        path = self._get_editor_video_path()
        if not path: return
        s, e = self.trim_start_spin.value(), self.trim_end_spin.value()
        if e <= s: QMessageBox.warning(self,"Lỗi","Thời gian kết thúc phải lớn hơn bắt đầu."); return
        out = self._get_editor_output_path(path,"trimmed")
        self._editor_log_msg(f"✂ Cắt {s:.1f}s → {e:.1f}s ...")
        threading.Thread(target=self._do_editor_task,args=("trim",path,out,{"start_time":s,"end_time":e}),daemon=True).start()

    def _editor_change_speed(self):
        path = self._get_editor_video_path()
        if not path: return
        sp = self.editor_speed_spin.value()
        out = self._get_editor_output_path(path,f"speed{sp:.2f}x")
        self._editor_log_msg(f"⏩ Tốc độ {sp}x ...")
        threading.Thread(target=self._do_editor_task,args=("speed",path,out,{"speed_factor":sp}),daemon=True).start()

    def _editor_crop(self):
        path = self._get_editor_video_path()
        if not path: return
        ratio = self.crop_ratio_combo.currentText().split(" ")[0]
        out = self._get_editor_output_path(path,f"crop{ratio.replace(':','x')}")
        self._editor_log_msg(f"⬛ Crop {ratio} ...")
        threading.Thread(target=self._do_editor_task,args=("crop",path,out,{"aspect_ratio":ratio}),daemon=True).start()

    def _editor_browse_music(self):
        path,_ = QFileDialog.getOpenFileName(self,"Chọn file nhạc","","Audio Files (*.mp3 *.wav *.m4a *.aac *.ogg *.flac);;All Files (*)")
        if path: self.music_file_input.setText(path)

    def _editor_add_music(self):
        path = self._get_editor_video_path()
        if not path: return
        music = self.music_file_input.text().strip()
        if not music or not os.path.exists(music): QMessageBox.warning(self,"Lỗi","Vui lòng chọn file nhạc nền."); return
        out = self._get_editor_output_path(path,"music")
        vol = self.music_vol_spin.value(); keep = self.music_keep_original.isChecked()
        self._editor_log_msg(f"🎵 Thêm nhạc nền (vol={vol:.2f}) ...")
        threading.Thread(target=self._do_editor_task,args=("music",path,out,{"music_path":music,"music_volume":vol,"keep_original":keep}),daemon=True).start()

    def _editor_browse_watermark(self):
        path,_ = QFileDialog.getOpenFileName(self,"Chọn ảnh watermark/logo","","Image Files (*.png *.jpg *.jpeg *.bmp *.svg);;All Files (*)")
        if path: self.watermark_file_input.setText(path)

    def _editor_add_watermark(self):
        path = self._get_editor_video_path()
        if not path: return
        wm = self.watermark_file_input.text().strip()
        if not wm or not os.path.exists(wm): QMessageBox.warning(self,"Lỗi","Vui lòng chọn ảnh watermark/logo."); return
        pos_map = {"Trên phải":"top-right","Trên trái":"top-left","Dưới phải":"bottom-right","Dưới trái":"bottom-left","Giữa":"center"}
        out = self._get_editor_output_path(path,"watermark")
        self._editor_log_msg(f"🖼 Watermark ({self.wm_position_combo.currentText()}) ...")
        threading.Thread(target=self._do_editor_task,args=("watermark",path,out,{
            "watermark_path":wm,"position":pos_map.get(self.wm_position_combo.currentText(),"top-right"),
            "opacity":self.wm_opacity_spin.value(),"scale":self.wm_scale_spin.value()}),daemon=True).start()

    def _editor_concat_add(self):
        paths,_ = QFileDialog.getOpenFileNames(self,"Thêm video","","Video Files (*.mp4 *.mkv *.avi *.mov *.webm);;All Files (*)")
        for p in paths:
            item = QListWidgetItem(os.path.basename(p)); item.setData(Qt.UserRole,p); self.concat_list.addItem(item)

    def _editor_concat_remove(self):
        row = self.concat_list.currentRow()
        if row >= 0: self.concat_list.takeItem(row)

    def _editor_concat(self):
        count = self.concat_list.count()
        if count < 2: QMessageBox.warning(self,"Lỗi","Cần ít nhất 2 video để ghép nối."); return
        paths = [self.concat_list.item(i).data(Qt.UserRole) for i in range(count)]
        output_dir = self.config.get("output_dir","") or os.path.join(os.path.expanduser("~"),"VideoTranslator_Output")
        os.makedirs(output_dir,exist_ok=True)
        out = os.path.join(output_dir,"concat_output.mp4")
        self._editor_log_msg(f"🔗 Ghép {count} video ...")
        threading.Thread(target=self._do_editor_task,args=("concat",None,out,{"input_paths":paths}),daemon=True).start()

    def _do_editor_task(self, task, input_path, output_path, params):
        """
        FIX 1: All UI calls go through signals (thread-safe).
        FIX 2: Speed change handles no-audio video correctly.
        """
        try:
            from video_editor import VideoEditor
            editor = VideoEditor()
            cb = self.signals.editor_log_signal.emit

            if task == "trim":
                editor.trim(input_path, output_path, params["start_time"], params["end_time"], progress_callback=cb)
            elif task == "speed":
                editor.change_speed(input_path, output_path, params["speed_factor"], progress_callback=cb)
            elif task == "crop":
                editor.crop_resize(input_path, output_path, params["aspect_ratio"], progress_callback=cb)
            elif task == "music":
                editor.add_background_music(input_path, params["music_path"], output_path,
                    music_volume=params["music_volume"], keep_original=params["keep_original"], progress_callback=cb)
            elif task == "watermark":
                editor.add_watermark(input_path, params["watermark_path"], output_path,
                    position=params["position"], opacity=params["opacity"], scale=params["scale"], progress_callback=cb)
            elif task == "concat":
                editor.concat_videos(params["input_paths"], output_path, progress_callback=cb)

            size_mb = os.path.getsize(output_path) / (1024*1024)
            self.signals.editor_log_signal.emit(f"✅ Xong!  {output_path}  ({size_mb:.1f} MB)")
            # FIX: load result via signal — not direct Qt widget call from thread
            self.signals.editor_load_signal.emit(output_path)
        except Exception as e:
            self.signals.editor_log_signal.emit(f"❌ Lỗi: {e}")

    # ── Settings ──────────────────────────────────────────────────────────────

    def _get_api_key(self):
        key = self.api_key_input.text().strip() or self.config.get("openai_api_key","")
        if not key: QMessageBox.warning(self,"Thiếu API Key","Vui lòng nhập OpenAI API Key trong tab Cài đặt."); return None
        return key

    def _get_base_url(self):
        url = self.base_url_input.text().strip() or self.config.get("openai_base_url","")
        return url if url else None

    def _browse_output_dir(self):
        d = QFileDialog.getExistingDirectory(self,"Chọn thư mục output")
        if d: self.output_dir_input.setText(d)

    def _save_settings(self):
        self.config.update({
            "openai_api_key": self.api_key_input.text().strip(),
            "fpt_api_key": self.fpt_api_key_input.text().strip(),
            "openai_base_url": self.base_url_input.text().strip(),
            "openai_model": self.model_combo.currentText(),
            "tts_model": self.tts_model_combo.currentText(),
            "tts_provider": self.tts_provider_combo.currentText(),
            "tts_speed": self._get_speed_value(),
            "output_dir": self.output_dir_input.text().strip(),
            "whisper_mode": self.whisper_mode_combo.currentText(),
            "whisper_model": self.whisper_combo.currentText(),
            "tts_voice": self.voice_combo.currentText(),
            "subtitle_font_size": self.font_size_spin.value(),
            "subtitle_position": self.sub_position_spin.value(),
        })
        save_config(self.config)
        self._log("✅ Đã lưu cài đặt.")
        QMessageBox.information(self,"Thành công","Đã lưu cài đặt!")

    # ── Voice / Whisper helpers ───────────────────────────────────────────────

    def _on_tts_provider_changed(self, text): self._update_voice_options(); self._update_speed_visibility()
    def _on_whisper_mode_changed(self, text): self._update_whisper_model_options()

    def _update_voice_options(self):
        self.voice_combo.clear()
        p = self.tts_provider_combo.currentText()
        if "OpenAI" in p:
            self.voice_combo.addItems(["alloy","ash","ballad","coral","echo","fable","onyx","nova","sage","shimmer"])
            saved = self.config.get("tts_voice","alloy")
            if saved in [self.voice_combo.itemText(i) for i in range(self.voice_combo.count())]: self.voice_combo.setCurrentText(saved)
        elif "Google" in p:
            self.voice_combo.addItems(["vi (Tiếng Việt)","en (English)","zh-CN (Chinese Simplified)","zh-TW (Chinese Traditional)","ja (Japanese)","ko (Korean)","th (Thai)","fr (French)"])
        elif "Edge" in p:
            self.voice_combo.addItems(["vi-VN-HoaiMyNeural (Nữ VN)","vi-VN-NamMinhNeural (Nam VN)","en-US-JennyNeural (Nữ US)","en-US-GuyNeural (Nam US)","en-GB-SoniaNeural (Nữ UK)","zh-CN-XiaoxiaoNeural (Nữ CN)","zh-CN-YunxiNeural (Nam CN)","ja-JP-NanamiNeural (Nữ JP)","ko-KR-SunHiNeural (Nữ KR)"])
        elif "FPT" in p:
            self.voice_combo.addItems(["banmai (Nữ miền Bắc)","thuminh (Nữ miền Bắc)","leminh (Nam miền Bắc)","myan (Nữ miền Trung)","giahuy (Nam miền Trung)","lannhi (Nữ miền Nam)","lianh (Nữ miền Nam)"])

    def _update_speed_visibility(self):
        p = self.tts_provider_combo.currentText(); self.speed_combo.setVisible("Edge" in p or "FPT" in p)

    def _update_whisper_model_options(self):
        self.whisper_combo.clear()
        if "API" in self.whisper_mode_combo.currentText(): self.whisper_combo.addItems(["whisper-1"])
        else:
            self.whisper_combo.addItems(["tiny","base","small","medium","large"])
            saved = self.config.get("whisper_model","base")
            if saved in [self.whisper_combo.itemText(i) for i in range(self.whisper_combo.count())]: self.whisper_combo.setCurrentText(saved)

    def _get_whisper_mode(self): return "api" if "API" in self.whisper_mode_combo.currentText() else "local"
    def _get_tts_provider_key(self):
        t = self.tts_provider_combo.currentText()
        if "OpenAI" in t: return "openai"
        if "Google" in t: return "google"
        if "FPT" in t: return "fptai"
        return "edge"
    def _get_voice_value(self): return self.voice_combo.currentText().split(" (")[0].strip()
    def _get_speed_value(self): return {"Chậm":"slow","Bình thường":"normal","Nhanh":"fast"}.get(self.speed_combo.currentText(),"normal")
    def _get_edge_rate(self): return {"slow":"-20%","normal":"+0%","fast":"+20%"}.get(self._get_speed_value(),"+0%")

    def _create_tts_engine(self, api_key=None):
        from tts_generator import create_tts_engine
        p = self._get_tts_provider_key(); v = self._get_voice_value()
        if p == "openai": return create_tts_engine("openai",api_key=api_key,model=self.tts_model_combo.currentText(),voice=v,base_url=self._get_base_url())
        elif p == "google": return create_tts_engine("google",lang=v)
        elif p == "edge": return create_tts_engine("edge",voice=v,rate=self._get_edge_rate())
        elif p == "fptai":
            fk = self.fpt_api_key_input.text().strip() or self.config.get("fpt_api_key","")
            return create_tts_engine("fptai",api_key=fk,voice=v,speed=self._get_speed_value())

    # ── Main workflow ─────────────────────────────────────────────────────────

    def _on_browse_file(self):
        path,_ = QFileDialog.getOpenFileName(self,"Chọn Video","","Video Files (*.mp4 *.mkv *.avi *.mov *.webm *.flv);;All Files (*)")
        if path:
            self.file_path_input.setText(path); self.current_video_path = path
            self._log(f"Đã chọn file: {path}"); self._update_button_states()
            threading.Thread(target=self._detect_sub_position,args=(path,),daemon=True).start()

    def _detect_sub_position(self, video_path):
        try:
            from video_processor import VideoProcessor
            pos = VideoProcessor().detect_subtitle_position(video_path,progress_callback=self.signals.progress.emit)
            self.sub_position_spin.setValue(pos); self.signals.progress.emit(f"Vị trí phụ đề tự động: {pos}% từ đáy")
        except Exception as e:
            self.signals.progress.emit(f"Không thể quét phụ đề gốc: {e}")

    def _on_download(self):
        url = self.url_input.text().strip()
        if not url: QMessageBox.warning(self,"Lỗi","Vui lòng nhập URL video."); return
        self._set_busy(True); threading.Thread(target=self._do_download,args=(url,),daemon=True).start()

    def _do_download(self, url):
        try:
            from downloader import VideoDownloader
            path = VideoDownloader().download(url,progress_callback=self.signals.progress.emit)
            self.current_video_path = path; self.signals.progress.emit(f"Video đã tải: {path}")
            self._detect_sub_position(path); self.signals.finished.emit("download")
        except Exception as e: self.signals.error.emit(f"Lỗi tải video: {e}")

    def _on_extract(self):
        if not self.current_video_path: return
        wm = self._get_whisper_mode(); api_key = None
        if wm == "api":
            api_key = self._get_api_key()
            if not api_key: return
        self._set_busy(True); threading.Thread(target=self._do_extract,args=(wm,api_key),daemon=True).start()

    def _do_extract(self, whisper_mode=None, api_key=None):
        try:
            from subtitle_extractor import create_extractor
            if whisper_mode is None: whisper_mode = self._get_whisper_mode()
            if whisper_mode == "api":
                if api_key is None: api_key = self.api_key_input.text().strip() or self.config.get("openai_api_key","")
                self.signals.progress.emit("Sử dụng OpenAI Whisper API...")
                extractor = create_extractor("api",api_key=api_key,base_url=self._get_base_url())
            else:
                model = self.whisper_combo.currentText(); self.signals.progress.emit(f"Sử dụng Whisper local ({model})...")
                extractor = create_extractor("local",model_name=model)
            segments, lang = extractor.extract_subtitles(self.current_video_path,progress_callback=self.signals.progress.emit)
            self.current_segments = segments
            self.signals.progress.emit(f"Trích xuất xong: {len(segments)} đoạn (ngôn ngữ: {lang})")
            self.signals.finished.emit("extract")
        except Exception as e: self.signals.error.emit(f"Lỗi trích xuất phụ đề: {e}")

    def _on_translate(self):
        if not self.current_segments: return
        api_key = self._get_api_key()
        if not api_key: return
        self._set_busy(True); threading.Thread(target=self._do_translate,args=(api_key,),daemon=True).start()

    def _do_translate(self, api_key):
        try:
            from translator import Translator
            translator = Translator(api_key=api_key,model=self.model_combo.currentText(),base_url=self._get_base_url())
            self.current_segments = translator.translate_segments(self.current_segments,target_lang="Vietnamese",progress_callback=self.signals.progress.emit)
            for seg in self.current_segments[:3]: self.signals.progress.emit(f"  [{seg['text']}] → [{seg.get('translated_text','')}]")
            if len(self.current_segments) > 3: self.signals.progress.emit(f"  ... và {len(self.current_segments)-3} đoạn khác")
            self.signals.finished.emit("translate")
        except Exception as e: self.signals.error.emit(f"Lỗi dịch: {e}")

    def _on_tts(self):
        if not self.current_segments: return
        p = self._get_tts_provider_key(); api_key = None
        if p == "openai":
            api_key = self._get_api_key()
            if not api_key: return
        elif p == "fptai":
            fk = self.fpt_api_key_input.text().strip() or self.config.get("fpt_api_key","")
            if not fk: QMessageBox.warning(self,"Thiếu FPT API Key","Nhập FPT.AI API Key trong Cài đặt.\nĐăng ký: https://fpt.ai/tts"); return
        self._set_busy(True); threading.Thread(target=self._do_tts,args=(api_key,),daemon=True).start()

    def _do_tts(self, api_key):
        try:
            tts = self._create_tts_engine(api_key=api_key)
            self.signals.progress.emit(f"TTS: {self.tts_provider_combo.currentText()}")
            self.current_audio_files = tts.generate_all_segments(self.current_segments,progress_callback=self.signals.progress.emit)
            self.signals.finished.emit("tts")
        except Exception as e: self.signals.error.emit(f"Lỗi tạo giọng nói: {e}")

    def _on_export(self):
        if not self.current_audio_files: return
        self._set_busy(True); threading.Thread(target=self._do_export,daemon=True).start()

    def _do_export(self):
        try:
            from video_processor import VideoProcessor
            processor = VideoProcessor()
            output_dir = self.output_dir_input.text().strip() or self.config.get("output_dir","") or os.path.join(os.path.expanduser("~"),"VideoTranslator_Output")
            os.makedirs(output_dir,exist_ok=True)
            base_name = os.path.splitext(os.path.basename(self.current_video_path))[0]
            output_path = os.path.join(output_dir,f"{base_name}_vi.mp4")
            processor.export_video(video_path=self.current_video_path,segments=self.current_segments,audio_files=self.current_audio_files,output_path=output_path,font_size=self.font_size_spin.value(),keep_original_audio=self.keep_audio_check.isChecked(),subtitle_position=self.sub_position_spin.value(),progress_callback=self.signals.progress.emit)
            self.signals.progress.emit(f"Video đã xuất: {output_path}"); self.signals.finished.emit("export")
        except Exception as e: self.signals.error.emit(f"Lỗi xuất video: {e}")

    def _on_process_all(self):
        if not self.current_video_path:
            url = self.url_input.text().strip()
            if not url: QMessageBox.warning(self,"Lỗi","Vui lòng nhập URL hoặc chọn file video."); return
        api_key = self._get_api_key()
        if not api_key: return
        self._set_busy(True); threading.Thread(target=self._do_all,args=(api_key,),daemon=True).start()

    def _do_all(self, api_key):
        try:
            if not self.current_video_path:
                self.signals.progress.emit("=== BƯỚC 1: Tải video ===")
                from downloader import VideoDownloader
                self.current_video_path = VideoDownloader().download(self.url_input.text().strip(),progress_callback=self.signals.progress.emit)
            self._detect_sub_position(self.current_video_path)
            self.signals.progress.emit("=== BƯỚC 2: Trích xuất phụ đề ===")
            from subtitle_extractor import create_extractor
            wm = self._get_whisper_mode()
            extractor = create_extractor("api",api_key=api_key,base_url=self._get_base_url()) if wm=="api" else create_extractor("local",model_name=self.whisper_combo.currentText())
            self.current_segments, lang = extractor.extract_subtitles(self.current_video_path,progress_callback=self.signals.progress.emit)
            self.signals.progress.emit("=== BƯỚC 3: Dịch sang tiếng Việt ===")
            from translator import Translator
            self.current_segments = Translator(api_key=api_key,model=self.model_combo.currentText(),base_url=self._get_base_url()).translate_segments(self.current_segments,target_lang="Vietnamese",progress_callback=self.signals.progress.emit)
            self.signals.progress.emit("=== BƯỚC 4: Tạo giọng đọc ===")
            tts = self._create_tts_engine(api_key=api_key)
            self.current_audio_files = tts.generate_all_segments(self.current_segments,progress_callback=self.signals.progress.emit)
            self.signals.progress.emit("=== BƯỚC 5: Xuất video ===")
            from video_processor import VideoProcessor
            output_dir = self.output_dir_input.text().strip() or self.config.get("output_dir","") or os.path.join(os.path.expanduser("~"),"VideoTranslator_Output")
            os.makedirs(output_dir,exist_ok=True)
            base_name = os.path.splitext(os.path.basename(self.current_video_path))[0]
            output_path = os.path.join(output_dir,f"{base_name}_vi.mp4")
            VideoProcessor().export_video(video_path=self.current_video_path,segments=self.current_segments,audio_files=self.current_audio_files,output_path=output_path,font_size=self.font_size_spin.value(),keep_original_audio=self.keep_audio_check.isChecked(),subtitle_position=self.sub_position_spin.value(),progress_callback=self.signals.progress.emit)
            self.signals.progress.emit(f"\n✅ HOÀN THÀNH! Video: {output_path}"); self.signals.finished.emit("all")
        except Exception as e: self.signals.error.emit(str(e))

    def _on_task_finished(self, task): self._set_busy(False)
    def _on_error(self, msg): self._set_busy(False); self._log(f"❌ LỖI: {msg}"); QMessageBox.critical(self,"Lỗi",msg)


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    palette = QPalette()
    palette.setColor(QPalette.Window,          QColor("#0f1117"))
    palette.setColor(QPalette.WindowText,      QColor("#e2e8f0"))
    palette.setColor(QPalette.Base,            QColor("#0f1117"))
    palette.setColor(QPalette.AlternateBase,   QColor("#1a1f2e"))
    palette.setColor(QPalette.ToolTipBase,     QColor("#1a1f2e"))
    palette.setColor(QPalette.ToolTipText,     QColor("#e2e8f0"))
    palette.setColor(QPalette.Text,            QColor("#e2e8f0"))
    palette.setColor(QPalette.Button,          QColor("#2d3748"))
    palette.setColor(QPalette.ButtonText,      QColor("#e2e8f0"))
    palette.setColor(QPalette.BrightText,      QColor("#ffffff"))
    palette.setColor(QPalette.Highlight,       QColor("#3b82f6"))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    app.setPalette(palette)
    app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
