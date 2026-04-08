import sys
import sqlite3
from PySide6.QtWidgets import *
from PySide6.QtGui import QAction

class DatabaseManager:
    def __init__(self, db_name='film.db'):
        self.db_name = db_name
        self.create_table()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
        
    def create_table(self):
        with self.get_connection() as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS film (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    judul TEXT NOT NULL,
                    durasi TEXT NOT NULL,
                    kategori TEXT NOT NULL
                )
            ''')
            
    def tambah(self, judul, durasi, kategori):
        with self.get_connection() as conn:
            conn.execute('INSERT INTO film (judul, durasi, kategori) VALUES (?, ?, ?)', (judul, durasi, kategori))
    
    def ambil_semua(self):
        with self.get_connection() as conn:
            return conn.execute('SELECT * FROM film ORDER BY id DESC').fetchall()
    
    def hapus(self, id):
        with self.get_connection() as conn:
            conn.execute('DELETE FROM film WHERE id = ?', (id,))

class mainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.setup_ui()
        style_data = self.stylee("style.css")
        self.setStyleSheet(style_data)
        self.load_data()
        self.id_terpilih = None

    def setup_ui(self):
        self.setWindowTitle("Data Film")
        self.resize(800, 500)
        
        self.menu_bar = self.menuBar()
        self.menu_tentang = self.menu_bar.addMenu("Tentang")
        self.aksi_info = QAction("Info", self)
        self.aksi_info.triggered.connect(self.tampilkan_info)
        self.menu_tentang.addAction(self.aksi_info)
        
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Nama: Naufal Ihsanul | NIM: 12345678")
        
        widget_utama = QWidget()
        self.setCentralWidget(widget_utama)
        
        layout_utama = QHBoxLayout()
        widget_utama.setLayout(layout_utama)
        
        layout_kiri = QVBoxLayout()
        
        self.labelJudul = QLabel("Judul Film:")
        self.inputJudul = QLineEdit()
        self.inputJudul.setObjectName("inputJudul")
        
        self.labelDurasi = QLabel("Durasi Film (Menit):")
        self.inputDurasi = QLineEdit()
        self.inputDurasi.setObjectName("inputDurasi")
        
        self.labelKategori = QLabel("Pilih Kategori:")
        self.kategoriGenre = QComboBox()
        self.kategoriGenre.setObjectName("kategoriGenre")
        self.kategoriGenre.addItems(['Pilih Kategori','Aksi','Animasi','Drama'])
        
        self.tombolSimpan = QPushButton("Simpan")
        self.tombolSimpan.setObjectName("tombolSimpan")
        self.tombolSimpan.clicked.connect(self.simpan_data)
        
        self.tombolHapus = QPushButton("Hapus") 
        self.tombolHapus.setObjectName("tombolHapus")
        self.tombolHapus.clicked.connect(self.hapus_data)
        
        self.tombolClear = QPushButton("Bersihkan Form")
        self.tombolClear.setObjectName("tombolClear")
        self.tombolClear.clicked.connect(self.bersihkan_form)
        
        layout_kiri.addWidget(self.labelJudul)
        layout_kiri.addWidget(self.inputJudul)
        layout_kiri.addWidget(self.labelDurasi)
        layout_kiri.addWidget(self.inputDurasi)
        layout_kiri.addWidget(self.labelKategori)
        layout_kiri.addWidget(self.kategoriGenre)
        
        layoutHorizontal = QHBoxLayout()
        layoutHorizontal.addWidget(self.tombolSimpan)
        layoutHorizontal.addWidget(self.tombolHapus)
        layoutHorizontal.addWidget(self.tombolClear)
        
        layout_kiri.addLayout(layoutHorizontal)
        layout_kiri.addStretch()
        
        self.tabelData = QTableWidget()
        self.tabelData.setColumnCount(4)
        self.tabelData.setHorizontalHeaderLabels(["ID", "Judul", "Durasi", "Kategori"])
        self.tabelData.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabelData.setSelectionBehavior(QTableWidget.SelectRows)
        self.tabelData.cellClicked.connect(self.pilih_baris)
        self.tabelData.setObjectName("tabelData")
        
        layout_utama.addLayout(layout_kiri, 1)
        layout_utama.addWidget(self.tabelData, 2)

    def simpan_data(self):
        judul = self.inputJudul.text().strip()
        durasi = self.inputDurasi.text().strip()
        kategori = self.kategoriGenre.currentText()
        
        if not judul or not durasi or kategori == 'Pilih Kategori':
            QMessageBox.warning(self, "Peringatan", "Semua field wajib diisi!")
            return
            
        if not durasi.isdigit():
            QMessageBox.warning(self, "Peringatan", "Durasi harus berupa angka!")
            return
            
        self.db.tambah(judul, durasi, kategori)
        QMessageBox.information(self, "Berhasil", "Data berhasil disimpan!")
        self.bersihkan_form()
        self.load_data()
        
    def hapus_data(self):
        if self.id_terpilih is None:
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan dihapus terlebih dahulu!")
            return
            
        konfirmasi = QMessageBox.question(self, "Konfirmasi", "Yakin ingin menghapus data ini?")
        if konfirmasi == QMessageBox.Yes:
            self.db.hapus(self.id_terpilih)
            QMessageBox.information(self, "Berhasil", "Data berhasil dihapus!")
            self.bersihkan_form()
            self.load_data()
            
    def bersihkan_form(self):
        self.inputJudul.clear()
        self.inputDurasi.clear()
        self.kategoriGenre.setCurrentIndex(0)
        self.id_terpilih = None
        self.tabelData.clearSelection()
        
    def load_data(self):
        self.tabelData.setRowCount(0)
        data = self.db.ambil_semua()
        for baris_index, baris_data in enumerate(data):
            self.tabelData.insertRow(baris_index)
            self.tabelData.setItem(baris_index, 0, QTableWidgetItem(str(baris_data['id'])))
            self.tabelData.setItem(baris_index, 1, QTableWidgetItem(baris_data['judul']))
            self.tabelData.setItem(baris_index, 2, QTableWidgetItem(baris_data['durasi'] + ' Menit'))
            self.tabelData.setItem(baris_index, 3, QTableWidgetItem(baris_data['kategori']))
            
    def pilih_baris(self, baris, kolom):
        self.id_terpilih = int(self.tabelData.item(baris, 0).text())
        self.inputJudul.setText(self.tabelData.item(baris, 1).text())
        self.inputDurasi.setText(self.tabelData.item(baris, 2).text().replace(' Menit', ''))
        self.kategoriGenre.setCurrentText(self.tabelData.item(baris, 3).text())
        
    def tampilkan_info(self):
        QMessageBox.information(self, "Tentang Aplikasi", "Nama: Naufal Ihsanul\nNIM: 12345678")

    def stylee(self, filename):
        try:
            with open(filename, 'r') as f:
                return f.read()
        except FileNotFoundError:
            return ""

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = mainWindow()
    window.show()
    sys.exit(app.exec())