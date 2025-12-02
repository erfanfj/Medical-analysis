"""
Dark-Themed PyQt5 GUI for Medical AI Diagnosis
"""

import sys
import os
from functools import partial
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFileDialog, QTextEdit, QTabWidget, QFormLayout, QLineEdit,
    QMessageBox, QProgressBar, QGroupBox
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from utils import analyze_blood_test
# Utils imports
# try:
#     from utils import (
#         analyze_mri_cancer,
#         analyze_blood_test,
#         analyze_tooth,
#         analyze_mri_tumor,
#         analyze_fracture,
#     )
# except:
analyze_mri_cancer = None
# analyze_blood_test = None
analyze_tooth = None
analyze_mri_tumor = None
analyze_fracture = None

# -------------- THEME (Dark Modern) ----------------
DARK_STYLE = """
QWidget {
    background-color: #121212;
    color: #eeeeee;
    font-family: "Segoe UI", sans-serif;
    font-size: 14px;
}

QTabWidget::pane {
    border: 1px solid #333;
}

QTabBar::tab {
    background: #1e1e1e;
    color: #cccccc;
    padding: 10px;
    border: 1px solid #333;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    min-width: 120px;
}

QTabBar::tab:selected {
    background: #292929;
    color: #ffffff;
    font-weight: bold;
}

QLabel {
    font-size: 15px;
}

QPushButton {
    background-color: #1e88e5;
    color: white;
    border-radius: 6px;
    padding: 8px 16px;
}
QPushButton:hover {
    background-color: #42a5f5;
}
QPushButton:disabled {
    background-color: #555;
}

QLineEdit {
    background-color: #1e1e1e;
    border: 1px solid #444;
    padding: 6px;
    border-radius: 4px;
    color: #fff;
}

QTextEdit {
    background-color: #1a1a1a;
    border: 1px solid #333;
    padding: 10px;
    border-radius: 6px;
    color: #eee;
}

QGroupBox {
    border: 1px solid #333;
    margin-top: 12px;
    border-radius: 6px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

QProgressBar {
    border: 1px solid #444;
    border-radius: 4px;
    text-align: center;
    background: #222;
    color: white;
}
QProgressBar::chunk {
    background-color: #00c853;
    width: 20px;
}
"""

# ---------------------------------------------------

class WorkerThread(QThread):
    finished = pyqtSignal(object)

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.finished.emit({'ok': True, 'result': result})
        except Exception as e:
            self.finished.emit({'ok': False, 'error': str(e)})


class ImageAnalysisWidget(QWidget):
    def __init__(self, title, analysis_func):
        super().__init__()
        self.analysis_func = analysis_func
        self.image_path = None

        layout = QVBoxLayout()

        # Buttons row
        btn_layout = QHBoxLayout()
        self.upload_btn = QPushButton('آپلود تصویر')
        self.upload_btn.clicked.connect(self.select_image)
        btn_layout.addWidget(self.upload_btn)

        self.run_btn = QPushButton('تحلیل')
        self.run_btn.clicked.connect(self.run_analysis)
        self.run_btn.setEnabled(False)
        btn_layout.addWidget(self.run_btn)
        layout.addLayout(btn_layout)

        # Image preview
        self.image_label = QLabel('پیش‌نمایش تصویر')
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setFixedSize(450, 330)
        self.image_label.setStyleSheet('border: 1px solid #555; border-radius: 6px;')
        layout.addWidget(self.image_label, alignment=Qt.AlignCenter)

        # Progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # Output
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        layout.addWidget(self.result_text)

        self.setLayout(layout)

    def select_image(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'انتخاب تصویر', '', 'Images (*.png *.jpg *.jpeg *.bmp)')
        if fname:
            self.image_path = fname
            self.show_image(fname)
            self.run_btn.setEnabled(True)

    def show_image(self, path):
        pix = QPixmap(path)
        if pix.isNull():
            self.image_label.setText('تصویر قابل بارگذاری نیست')
            return
        scaled = pix.scaled(self.image_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_label.setPixmap(scaled)

    def run_analysis(self):
        if not self.analysis_func:
            QMessageBox.critical(self, 'خطا', 'توابع در utils یافت نشد.')
            return
        if not self.image_path:
            QMessageBox.warning(self, 'هشدار', 'ابتدا تصویر را انتخاب کنید.')
            return

        self.progress.setVisible(True)
        self.result_text.clear()
        self.run_btn.setEnabled(False)
        self.upload_btn.setEnabled(False)

        self.worker = WorkerThread(self.analysis_func, self.image_path)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def on_finished(self, payload):
        self.progress.setVisible(False)
        self.run_btn.setEnabled(True)
        self.upload_btn.setEnabled(True)

        if not payload.get('ok'):
            QMessageBox.critical(self, 'خطا', payload.get('error'))
            return

        res = payload['result']
        label = res.get('label', 'نتیجه موجود نیست')
        details = res.get('details', '')
        annotated = res.get('annotated_image')

        self.result_text.setPlainText(f"نتیجه: {label}\n\n{details}")

        if annotated and os.path.exists(annotated):
            self.show_image(annotated)


class BloodTestWidget(QWidget):
    def __init__(self, analysis_func):
        super().__init__()
        self.analysis_func = analysis_func

        layout = QVBoxLayout()

        # ----------------------------------------------------------
        # Input Form
        # ----------------------------------------------------------
        form = QFormLayout()
        self.inputs = {}
        fields = [
            ('WBC', 'WBC'),
            ('RBC', 'RBC'),
            ('Hemoglobin', 'Hemoglobin'),
            ('Hematocrit', 'Hematocrit'),
            ('Platelets', 'Platelets'),
            ('Glucose', 'Glucose'),
            ('Creatinine', 'Creatinine'),
        ]
        for label, key in fields:
            le = QLineEdit()
            le.setPlaceholderText("مثال: 5.2")
            form.addRow(label, le)
            self.inputs[key] = le

        box = QGroupBox('ورودی آزمایش خون')
        box.setLayout(form)
        layout.addWidget(box)

        # ----------------------------------------------------------
        # Buttons
        # ----------------------------------------------------------
        btns = QHBoxLayout()

        self.run_btn = QPushButton('تحلیل')
        self.run_btn.clicked.connect(self.run_analysis)
        btns.addWidget(self.run_btn)

        self.clear_btn = QPushButton('پاک‌سازی')
        self.clear_btn.clicked.connect(self.clear_fields)
        btns.addWidget(self.clear_btn)

        layout.addLayout(btns)

        # ----------------------------------------------------------
        # Progress Bar
        # ----------------------------------------------------------
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # ----------------------------------------------------------
        # Output Box
        # ----------------------------------------------------------
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        layout.addWidget(self.result_text)

        self.setLayout(layout)

    # --------------------------------------------------------------
    # Clear inputs
    # --------------------------------------------------------------
    def clear_fields(self):
        for i in self.inputs.values():
            i.clear()
        self.result_text.clear()

    # --------------------------------------------------------------
    # Run blood test analysis
    # --------------------------------------------------------------
    def run_analysis(self):
        try:
            # Progress Bar
            self.progress.setVisible(True)
            self.progress.setValue(30)

            # جمع کردن ورودی‌ها
            values = {}
            for key, widget in self.inputs.items():
                text = widget.text().strip()
                if text == "":
                    raise ValueError(f"مقدار '{key}' خالی است.")
                values[key] = float(text)

            self.progress.setValue(60)

            # اجرای تابع تحلیل
            result = self.analysis_func(values)
            self.progress.setValue(100)

            # ساخت خروجی زیبا
            output_text = f"""
            🔷 **خلاصه:**  
            {result["summary"]}

            🔶 **علائم:**  
            {result["symptoms"]}

            🔸 **جزئیات:**  
            {result["details"]}
                        """

            self.result_text.setMarkdown(output_text)

        except Exception as e:
            self.result_text.setText(f"❌ خطا: {str(e)}")

        finally:
            self.progress.setVisible(False)

    def run_analysis(self):
        if not self.analysis_func:
            QMessageBox.critical(self, 'خطا', 'تحلیل خون در utils یافت نشد.')
            return

        values = {}
        for k, le in self.inputs.items():
            if le.text().strip():
                try:
                    values[k] = float(le.text())
                except:
                    QMessageBox.warning(self, 'خطا', f'مقدار {k} باید عدد باشد')
                    return

        self.progress.setVisible(True)
        self.run_btn.setEnabled(False)
        self.clear_btn.setEnabled(False)

        self.worker = WorkerThread(self.analysis_func, values)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def on_finished(self, payload):
        self.progress.setVisible(False)
        self.run_btn.setEnabled(True)
        self.clear_btn.setEnabled(True)

        if not payload.get('ok'):
            QMessageBox.critical(self, 'خطا', payload.get('error'))
            return

        res = payload['result']
        summary = res.get('summary', '')
        flags = res.get('flags', {})
        details = res.get('details', '')

        msg = f"خلاصه:\n{summary}\n\nعلائم:\n"
        for k,v in flags.items(): msg += f"- {k}: {v}\n"
        msg += f"\nجزئیات:\n{details}"

        self.result_text.setPlainText(msg)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Zenix Medical AI - Dark Edition')
        self.resize(950, 720)

        layout = QVBoxLayout()

        tabs = QTabWidget()
        tabs.addTab(ImageAnalysisWidget('MRI سرطان', analyze_mri_cancer), 'MRI سرطان')
        tabs.addTab(BloodTestWidget(analyze_blood_test), 'آزمایش خون')
        tabs.addTab(ImageAnalysisWidget('دندان', analyze_tooth), 'تحلیل دندان')
        tabs.addTab(ImageAnalysisWidget('تومور', analyze_mri_tumor), 'تشخیص تومور')
        tabs.addTab(ImageAnalysisWidget('شکستگی', analyze_fracture), 'تشخیص شکستگی')

        layout.addWidget(tabs)

        info = QLabel('⚠️ این نرم‌افزار کمکی است و جایگزین تشخیص پزشک نیست.')
        info.setAlignment(Qt.AlignCenter)
        layout.addWidget(info)

        self.setLayout(layout)


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLE)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()