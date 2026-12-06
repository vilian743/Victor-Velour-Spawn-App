import random
import sys
import time
from pathlib import Path
from updater import lancer_mise_a_jour_si_disponible

APP_VERSION = "1.0.0"
GITHUB_OWNER = "vilian743"
GITHUB_REPO = "Victor-Velour-Spawn-App"

from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainterPath, QRegion

from PySide6.QtCore import QTimer, QUrl, Qt
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

INTERVALLE_MS = 10 * 60 * 1000


class MiniVideo(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Victor Velour")
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
        )
        self.resize(320, 180)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setMuted(False)
        self.audio.setVolume(1.0)

        self.video = QVideoWidget(self)
        self.player.setVideoOutput(self.video)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.video)

        self.player.mediaStatusChanged.connect(self.fin_de_video)

    def afficher(self, fichier: Path):
        self.player.setSource(QUrl.fromLocalFile(str(fichier.resolve())))

        ecran = QApplication.primaryScreen()
        if ecran:
            zone = ecran.availableGeometry()
            x = zone.x() + (zone.width() - self.width()) // 2
            y = zone.y() + 16
            self.move(x, y)

        self.show()
        self.raise_()
        self.player.play()

    def fermer(self):
        self.player.stop()
        self.hide()

    def fin_de_video(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.fermer()

    def appliquer_bords_arrondis(self):
        chemin = QPainterPath()
        chemin.addRoundedRect(QRectF(self.rect()), 16, 16)
        region = QRegion(chemin.toFillPolygon().toPolygon())
        self.setMask(region)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.appliquer_bords_arrondis()


class Application(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Victor Velour - Spawn")
        self.setFixedSize(560, 450)

        self.fichier_video = (
            Path(__file__).parent / "Videos" / "Victor_velour.mp4"
        )
        self.actif = False
        self.debut_tranche = 0.0

        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.faire_apparaitre)

        self.mini_video = MiniVideo()

        racine = QWidget()
        racine.setObjectName("racine")

        mise_en_page = QVBoxLayout(racine)
        mise_en_page.setContentsMargins(24, 24, 24, 24)

        carte = QFrame()
        carte.setObjectName("carte")

        contenu = QVBoxLayout(carte)
        contenu.setContentsMargins(28, 26, 28, 26)
        contenu.setSpacing(14)

        marque = QLabel("✦  LE \"PETIT\" MYSTÈRE")
        marque.setObjectName("marque")

        titre = QLabel("Victor Velour")
        titre.setObjectName("titre")

        sous_titre = QLabel(
            "Une apparition imprévisible dans ton aventure."
        )
        sous_titre.setObjectName("sous_titre")
        sous_titre.setWordWrap(True)

        separateur = QFrame()
        separateur.setObjectName("separateur")
        separateur.setFixedHeight(2)

        etiquette_statut = QLabel("STATUT")
        etiquette_statut.setObjectName("etiquette")

        self.notification = QLabel(
            "Tout est prêt. Active l’apparition pour voir Victor "
            "une fois à un moment imprévisible dans chaque période "
            "de 10 minutes."
        )
        self.notification.setObjectName("notification")
        self.notification.setWordWrap(True)
        self.notification.setMinimumSize(420, 78)
        self.notification.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        boutons = QHBoxLayout()
        boutons.setSpacing(12)

        self.bouton_activer = QPushButton("ACTIVER")
        self.bouton_activer.setObjectName("activer")
        self.bouton_activer.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bouton_activer.setMinimumHeight(60)
        self.bouton_activer.clicked.connect(self.activer)

        self.bouton_desactiver = QPushButton("DÉSACTIVER")
        self.bouton_desactiver.setObjectName("desactiver")
        self.bouton_desactiver.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bouton_desactiver.setMinimumHeight(60)
        self.bouton_desactiver.setEnabled(False)
        self.bouton_desactiver.clicked.connect(self.desactiver)

        boutons.addWidget(self.bouton_activer)
        boutons.addWidget(self.bouton_desactiver)

        contenu.addWidget(marque)
        contenu.addWidget(titre)
        contenu.addWidget(sous_titre)
        contenu.addWidget(separateur)
        contenu.addWidget(etiquette_statut)
        contenu.addWidget(self.notification)
        contenu.addStretch()
        contenu.addLayout(boutons)

        mise_en_page.addWidget(carte)
        self.setCentralWidget(racine)

        self.setStyleSheet("""
            QWidget#racine {
                background-color: #120609;
                background-image: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #3b0812,
                    stop: 0.55 #20070d,
                    stop: 1 #100509
                );
                color: #fffafa;
                font-family: "Georgia";
            }

            QFrame#carte {
                background-color: #210a10;
                border: 1px solid #6f1c2a;
                border-radius: 22px;
            }

            QLabel#marque {
                color: #ffffff;
                font-family: "Papyrus", "Segoe Print", "Georgia";
                font-size: 13px;
                font-weight: bold;
            }

            QLabel#titre {
                color: #ffffff;
                font-family: "Papyrus", "Segoe Print", "Georgia";
                font-size: 34px;
                font-weight: bold;
            }

            QLabel#sous_titre {
                color: #e7dfe1;
                font-family: "Georgia";
                font-size: 15px;
            }

            QFrame#separateur {
                background-color: #76202e;
                border: none;
                margin-top: 8px;
                margin-bottom: 4px;
            }

            QLabel#etiquette {
                color: #ffffff;
                font-family: "Papyrus", "Georgia";
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#notification {
                color: #fffafa;
                background-color: #2b0d14;
                border: 1px solid #64202d;
                border-left: 5px solid #ffffff;
                border-radius: 12px;
                padding: 12px 16px;
                font-family: "Georgia";
                font-size: 14px;
            }

            QPushButton#activer,
            QPushButton#desactiver {
                color: #ffffff;
                background-color: #690d1b;
                border: 2px solid #ffffff;
                border-radius: 14px;
                padding: 12px;
                font-family: "Papyrus", "Segoe Print", "Georgia";
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#activer {
                background-color: #790e20;
            }

            QPushButton#desactiver {
                background-color: #470a14;
            }

            QPushButton#activer:hover,
            QPushButton#desactiver:hover {
                background-color: #941329;
                border-color: #eeeeee;
            }

            QPushButton#activer:pressed,
            QPushButton#desactiver:pressed {
                background-color: #35070f;
            }

            QPushButton#activer:disabled,
            QPushButton#desactiver:disabled {
                color: #a99da0;
                background-color: #321018;
                border-color: #54343a;
            }
        """)

    def activer(self):
        if self.actif:
            return

        if not self.fichier_video.is_file():
            self.notification.setText(
                "Vidéo introuvable. Vérifie le fichier "
                "Videos/Victor_velour.mp4."
            )
            return

        self.actif = True
        self.bouton_activer.setEnabled(False)
        self.bouton_desactiver.setEnabled(True)

        self.notification.setText(
            "C’est activé ! Victor apparaîtra une fois par période "
            "de 10 minutes, à un moment imprévisible."
        )

        self.debut_tranche = time.monotonic()
        self.planifier_apparition()

    def desactiver(self):
        self.actif = False
        self.timer.stop()
        self.mini_video.fermer()

        self.bouton_activer.setEnabled(True)
        self.bouton_desactiver.setEnabled(False)
        self.notification.setText(
            "Apparitions désactivées. Tu peux la réactiver quand tu veux."
        )

    def planifier_apparition(self):
        if not self.actif:
            return

        instant = self.debut_tranche + random.uniform(
            0, INTERVALLE_MS / 1000
        )
        delai_ms = max(
            0,
            round((instant - time.monotonic()) * 1000),
        )
        self.timer.start(delai_ms)

    def faire_apparaitre(self):
        if not self.actif:
            return

        self.mini_video.afficher(self.fichier_video)

        self.debut_tranche += INTERVALLE_MS / 1000
        self.planifier_apparition()


if lancer_mise_a_jour_si_disponible(
    APP_VERSION,
    GITHUB_OWNER,
    GITHUB_REPO,
):
    sys.exit(0)

app = QApplication(sys.argv)
fenetre = Application()
fenetre.show()
sys.exit(app.exec())