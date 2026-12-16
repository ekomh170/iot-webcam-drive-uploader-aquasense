# IoT Webcam Drive Uploader

Program Python yang mengambil gambar dari webcam setiap 5 menit dan mengunggahnya otomatis ke Google Drive. Tugas 14 mata kuliah IoT, kelompok AquaSense.

Gambar yang gagal diunggah tidak hilang. Gambar disimpan dulu di `captures/pending/` dan dikirim ulang di siklus berikutnya.

## Kebutuhan

- Python 3.10 atau lebih baru
- Webcam (bawaan laptop atau USB)
- Akun Google

## Pengaturan Google Drive API

1. Buat project baru di [Google Cloud Console](https://console.cloud.google.com/), lalu aktifkan **Google Drive API**.
2. Isi data aplikasi di **Google Auth Platform** dengan tipe pengguna **External**.
3. Tambahkan Gmail yang dipakai sebagai **Test user**.
4. Buat OAuth client dengan tipe **Desktop app**, lalu simpan file JSON-nya sebagai `credentials/credentials.json`.

Program memakai scope `drive.file`, jadi aksesnya terbatas pada file dan folder yang dibuat oleh program ini.

## Cara menjalankan

Pasang library:

```
pip install -r requirements.txt
```

Salin `.env.example` menjadi `.env`. Nilai bawaannya sudah bisa dipakai.

| Variabel            | Bawaan                | Arti                              |
| ------------------- | --------------------- | --------------------------------- |
| `CAMERA_INDEX`      | `0`                   | Nomor webcam, 0 = webcam bawaan   |
| `INTERVAL_SECONDS`  | `300`                 | Jarak antargambar dalam detik     |
| `DRIVE_FOLDER_NAME` | `IoT-Webcam-Captures` | Nama folder utama di Google Drive |
| `JPEG_QUALITY`      | `90`                  | Kualitas JPG, 1 sampai 100        |

Uji satu gambar:

```
python main.py --once
```

Saat pertama dijalankan, browser terbuka untuk login Google. Token disimpan di `credentials/token.json`, jadi login berikutnya tidak perlu browser.

Jalankan setiap 5 menit (Ctrl+C untuk berhenti):

```
python main.py
```

## Hasil

Gambar tersusun per tanggal di Google Drive:

```
IoT-Webcam-Captures/
└── 2026-12-16/
    ├── webcam_2026-12-16_09-00-00.jpg
    └── webcam_2026-12-16_09-05-00.jpg
```

Setiap gambar diberi timestamp di kiri bawah. Catatan program ada di terminal dan `logs/app.log`.

## Struktur folder

```
iot-webcam-drive-uploader/
├── main.py                  Loop utama dan jadwal 5 menit
├── webcam_uploader/
│   ├── config.py            Membaca dan memeriksa konfigurasi
│   ├── camera.py            Mengambil gambar dan menulis timestamp
│   ├── drive_client.py      Login, membuat folder, mengunggah gambar
│   └── logger.py            Mencatat log ke terminal dan file
├── credentials/             credentials.json, token.json (tidak ikut ke GitHub)
├── captures/                dibuat otomatis
├── logs/                    dibuat otomatis
├── docs/screenshots/
├── .env.example
└── requirements.txt
```
