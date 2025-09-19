import sys
import os
import subprocess
import time
import json
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import (QApplication, QSystemTrayIcon, QMenu, QWidget, 
                            QVBoxLayout, QLabel, QPushButton, QMessageBox,
                            QHBoxLayout, QFrame, QSpacerItem, QSizePolicy, QStyle)
from PyQt6.QtGui import QIcon, QAction, QColor, QPainter, QLinearGradient, QPalette, QFont, QPixmap, QPainterPath
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect, QSize
from PyQt6.QtWidgets import QSystemTrayIcon

class GradientHeader(QLabel):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(60)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Gradient background
        gradient = QLinearGradient(0, 0, self.width(), 0)
        gradient.setColorAt(0, QColor("#1a2a6c"))  # Dark blue
        gradient.setColorAt(1, QColor("#b21f1f"))  # Dark red
        
        painter.fillRect(self.rect(), gradient)
        
        # Text with shadow effect
        font = QFont("Segoe UI", 14, QFont.Weight.Bold)
        painter.setFont(font)
        
        # Draw shadow
        shadow_rect = self.rect().adjusted(2, 2, 2, 2)
        painter.setPen(QColor(0, 0, 0, 150))
        painter.drawText(shadow_rect, Qt.AlignmentFlag.AlignCenter, self.text())
        
        # Draw main text
        painter.setPen(Qt.GlobalColor.white)
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())

class RoundedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setFixedHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Background
        path = QPainterPath()
        path.addRoundedRect(0, 0, self.width(), self.height(), 20, 20)
        
        if self.isDown():
            painter.fillPath(path, QColor("#2c3e50"))
        else:
            gradient = QLinearGradient(0, 0, 0, self.height())
            gradient.setColorAt(0, QColor("#3498db"))
            gradient.setColorAt(1, QColor("#2980b9"))
            painter.fillPath(path, gradient)
        
        # Text
        painter.setPen(Qt.GlobalColor.white)
        font = QFont("Segoe UI", 10, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())

class AgentCounterApp(QWidget):
    def __init__(self):
        super().__init__()
        self.counter_process = None
        self.message_count = 0
        self.is_running = False
        self.counter_file = Path(os.path.expanduser('~')) / 'hctc_counter.json'
        self.init_ui()
        self.init_tray()
        
        # Start counter update timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_counter_from_file)
        self.timer.start(1000)  # Update every second
        
    def init_ui(self):
        # Main window setup
        self.setWindowTitle('HCTC Agent Counter')
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(300, 200)
        
        # Create main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Add header with title and close button
        header = QWidget()
        header.setObjectName("header")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(15, 5, 5, 5)
        
        # Make header draggable
        self.drag_pos = None
        def mousePressEvent(event):
            if event.button() == Qt.MouseButton.LeftButton:
                self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                event.accept()
        
        def mouseMoveEvent(event):
            if event.buttons() == Qt.MouseButton.LeftButton and self.drag_pos is not None:
                self.move(event.globalPosition().toPoint() - self.drag_pos)
                event.accept()
        
        header.mousePressEvent = mousePressEvent
        header.mouseMoveEvent = mouseMoveEvent
        
        title_label = QLabel("HCTC Agent Counter")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 5px;
            }
        """)
        
        # Close button with better styling
        close_btn = QPushButton("×")
        close_btn.setFixedSize(24, 24)
        close_btn.setToolTip("Close Application")
        close_btn.setStyleSheet("""
            QPushButton {
                color: white;
                font-size: 18px;
                font-weight: bold;
                border: none;
                background: transparent;
                padding: 0;
                border-radius: 12px;
            }
            QPushButton:hover {
                background-color: #ff6b6b;
                color: white;
            }
        """)
        close_btn.clicked.connect(self.close_application)
        
        # Minimize button
        minimize_btn = QPushButton("−")  # This is an en dash, not a regular minus
        minimize_btn.setFixedSize(24, 24)
        minimize_btn.setToolTip("Minimize to Tray")
        minimize_btn.setStyleSheet("""
            QPushButton {
                color: white;
                font-size: 18px;
                font-weight: bold;
                border: none;
                background: transparent;
                padding: 0 0 3px 0;
                border-radius: 12px;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
                color: white;
            }
        """)
        minimize_btn.clicked.connect(self.hide)
        
        # Add buttons to header
        header_layout.addWidget(title_label, 1)
        header_layout.addWidget(minimize_btn)
        header_layout.addWidget(close_btn)
        
        # Add main content
        content = QWidget()
        content.setObjectName("content")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Counter label
        self.counter_label = QLabel("0")
        self.counter_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.counter_label.setStyleSheet("""
            QLabel {
                font-size: 48px;
                font-weight: bold;
                color: #2c3e50;
            }
        """)
        
        # Status indicator and label container
        status_container = QHBoxLayout()
        status_container.setSpacing(10)
        status_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Status indicator (colored dot)
        self.status_indicator = QLabel()
        self.status_indicator.setFixedSize(20, 20)
        self.status_indicator.setStyleSheet("""
            QLabel {
                background-color: #e74c3c;
                border-radius: 10px;
                border: 2px solid #c0392b;
            }
        """)
        
        # Status label
        self.status_label = QLabel("INACTIVE")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        
        status_container.addWidget(self.status_indicator)
        status_container.addWidget(self.status_label)
        
        # Button container
        button_container = QHBoxLayout()
        button_container.setSpacing(10)
        
        # Start/Stop button
        self.toggle_btn = QPushButton("Start Counter")
        self.toggle_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.toggle_btn.clicked.connect(self.toggle_counter)
        
        # Close button at bottom
        close_bottom_btn = QPushButton("Close")
        close_bottom_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        close_bottom_btn.clicked.connect(self.close_application)
        
        button_container.addWidget(self.toggle_btn)
        button_container.addWidget(close_bottom_btn)
        
        layout.addWidget(self.counter_label)
        layout.addLayout(status_container)
        layout.addLayout(button_container)
        
        # Add header and content to main layout
        main_layout.addWidget(header)
        main_layout.addWidget(content, 1)
        
        self.setLayout(main_layout)
        
        # Apply stylesheet
        self.setStyleSheet("""
            #header {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #1a2a6c, stop: 1 #b21f1f
                );
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            #content {
                background-color: white;
                border: 1px solid #dfe6e9;
                border-top: none;
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
            }
            QWidget {
                background: transparent;
            }
        """)
        
    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon("icon.ico"))
        
        # Create menu
        tray_menu = QMenu()
        
        # Add show/hide toggle
        show_hide_action = tray_menu.addAction("Show/Hide")
        show_hide_action.triggered.connect(self.toggle_visibility)
        
        tray_menu.addSeparator()
        
        # Add counter status
        self.tray_counter = tray_menu.addAction("Messages: 0")
        self.tray_counter.setEnabled(False)  # Make it non-clickable
        
        # Add monitoring status
        self.status_action = tray_menu.addAction("Status: Inactive")
        self.status_action.setEnabled(False)
        
        tray_menu.addSeparator()
        
        # Add toggle monitoring action
        self.toggle_action = tray_menu.addAction("Start Monitoring")
        self.toggle_action.triggered.connect(self.toggle_counter)
        
        tray_menu.addSeparator()
        
        # Add exit action
        exit_action = tray_menu.addAction("Exit")
        exit_action.triggered.connect(self.close_application)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        # Connect double click event
        self.tray_icon.activated.connect(self.tray_icon_activated)
        
        # Show welcome message
        self.tray_icon.showMessage(
            "HCTC Agent Counter",
            "The agent counter is running in the system tray.\nDouble-click to show/hide.\nRight-click for options.",
            QSystemTrayIcon.MessageIcon.Information,
            5000
        )
    
    def toggle_visibility(self):
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()
            self.raise_()
    
    def tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.toggle_visibility()
    
    def toggle_counter(self):
        if not self.is_running:
            try:
                # Start the counter
                self.counter_process = subprocess.Popen(
                    [sys.executable, 'whatsapp_agent_counter.py'],
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
                self.is_running = True
                self.update_ui_state()
                
                # Update tray menu if it exists
                if hasattr(self, 'toggle_action'):
                    self.toggle_action.setText("Stop Monitoring")
                if hasattr(self, 'status_action'):
                    self.status_action.setText("Status: Active")
                
                # Show notification
                self.tray_icon.showMessage(
                    "HCTC Agent Counter",
                    "Message monitoring has been started",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000
                )
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to start monitoring: {str(e)}")
        else:
            # Stop the counter
            if self.counter_process:
                self.counter_process.terminate()
                self.counter_process = None
                
            self.is_running = False
            self.update_ui_state()
            
            # Update tray menu if it exists
            if hasattr(self, 'toggle_action'):
                self.toggle_action.setText("Start Monitoring")
            if hasattr(self, 'status_action'):
                self.status_action.setText("Status: Inactive")
    
    def update_ui_state(self):
        if self.is_running:
            self.status_label.setText("ACTIVE")
            self.toggle_btn.setText("STOP MONITORING")
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #2ecc71;
                    border-radius: 10px;
                    border: 2px solid #27ae60;
                }
            """)
            self.toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                    min-width: 100px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
        else:
            self.status_label.setText("INACTIVE")
            self.toggle_btn.setText("START MONITORING")
            self.status_indicator.setStyleSheet("""
                QLabel {
                    background-color: #e74c3c;
                    border-radius: 10px;
                    border: 2px solid #c0392b;
                }
            """)
            self.toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #2ecc71;
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-weight: bold;
                    min-width: 100px;
                }
                QPushButton:hover {
                    background-color: #27ae60;
                }
            """)
    
    def animate_status_indicator(self, color):
        self.animation = QPropertyAnimation(self.status_indicator, b"size")
        self.animation.setDuration(300)
        self.animation.setStartValue(QSize(20, 20))
        self.animation.setEndValue(QSize(25, 25))
        self.animation.setEasingCurve(QEasingCurve.Type.OutBack)
        
        # Change color after animation
        self.animation.finished.connect(lambda: self.status_indicator.setStyleSheet(
            f"""
            QLabel {{
                background-color: {color.name()};
                border-radius: 12px;
                border: 2px solid {color.darker(120).name()};
            }}
            """
        ))
        
        self.animation.start()
    
    def increment_counter(self):
        self.message_count += 1
        self.counter_label.setText(str(self.message_count))
        
        # Animate the counter
        animation = QPropertyAnimation(self.counter_label, b"geometry")
        animation.setDuration(200)
        animation.setStartValue(QRect(
            self.counter_label.x(),
            self.counter_label.y() - 5,
            self.counter_label.width(),
            self.counter_label.height()
        ))
        animation.setEndValue(QRect(
            self.counter_label.x(),
            self.counter_label.y(),
            self.counter_label.width(),
            self.counter_label.height()
        ))
        animation.start()
    
    def update_counter_from_file(self):
        try:
            if self.counter_file.exists():
                with open(self.counter_file, 'r') as f:
                    data = json.load(f)
                    new_count = data.get('count', 0)
                    if new_count != self.message_count:
                        self.message_count = new_count
                        self.counter_label.setText(str(self.message_count))
                        
                        # Update tray menu counter
                        if hasattr(self, 'tray_counter'):
                            self.tray_counter.setText(f"Messages: {self.message_count}")
        except Exception as e:
            print(f"Error updating counter: {e}")
    
    def close_application(self):
        # Show confirmation dialog
        reply = QMessageBox.question(
            self, 'Close Application', 
            'Are you sure you want to close the HCTC Agent Counter?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.counter_process:
                self.counter_process.terminate()
            self.tray_icon.hide()  # Remove from system tray
            QApplication.quit()
    
    def quit_application(self):
        # Clean up before quitting
        if self.counter_process:
            self.counter_process.terminate()
        self.timer.stop()
        QApplication.quit()

def main():
    # Create application instance
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Set application info
    app.setApplicationName("HCTC Agent Counter")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("HCTC")
    
    # Set custom palette for dark mode
    dark_palette = app.palette()
    dark_palette.setColor(QPalette.ColorRole.Window, QColor(245, 247, 250))
    dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(44, 62, 80))
    dark_palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
    dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(245, 247, 250))
    dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(44, 62, 80))
    dark_palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.Text, QColor(44, 62, 80))
    dark_palette.setColor(QPalette.ColorRole.Button, QColor(52, 152, 219))
    dark_palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
    dark_palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
    dark_palette.setColor(QPalette.ColorRole.Link, QColor(41, 128, 185))
    dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(41, 128, 185))
    dark_palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.white)
    
    app.setPalette(dark_palette)
    
    # Create and show the application
    try:
        window = AgentCounterApp()
        window.show()
        
        # Apply window shadow effect
        window.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        window.setWindowFlags(Qt.WindowType.FramelessWindowHint | 
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Window)
        
        return app.exec()
    except Exception as e:
        QMessageBox.critical(None, "Error", f"Failed to start application: {str(e)}")
        return 1

if __name__ == '__main__':
    main()
