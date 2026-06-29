# Samudra Aquaterra — Bot Invoice Telegram

Bot Telegram gratis (tanpa n8n, tanpa biaya bulanan) untuk generate invoice
PDF otomatis dari pesan teks.

## Cara Pakai (setelah bot aktif)

Kirim pesan ke bot dengan format:

```
Buyer: Teow Hap
Kirim: Malaysia - Lumut
Tanggal: 26/06/2026
Barang: Pari Minyak, 52kg, RM17
Barang: Ketam, 23kg, RM33
Barang: Hepo 100 Up, 11.3kg, RM38
```

- Baris `Tanggal:` boleh dikosongkan — otomatis pakai tanggal hari ini.
- Bisa kirim berapa pun baris `Barang:`.
- Bot akan balas dengan file PDF invoice, lengkap dengan subtotal & total
  yang sudah dihitung otomatis.

---

## Cara Setup (sekali saja)

### 1. Bikin Bot Telegram (gratis, 2 menit)

1. Buka Telegram, cari **@BotFather**
2. Kirim `/newbot`
3. Ikuti instruksi: kasih nama bot (misal "Samudra Invoice Bot") dan
   username yang harus diakhiri `bot` (misal `samudra_invoice_bot`)
4. BotFather akan kasih **token** seperti:
   `123456789:ABCDefGhIjKLmnOpQRstUVwxYZ1234567890`
5. **Simpan token ini baik-baik** — jangan dibagikan ke siapa pun.

### 2. Push Code ke GitHub

1. Bikin repository baru di GitHub (boleh private)
2. Upload semua file di folder ini (`bot.py`, `invoice_template.html`,
   `requirements.txt`, `Dockerfile`, `.gitignore`)

### 3. Deploy ke Railway (gratis)

1. Daftar di [railway.app](https://railway.app) (bisa pakai akun GitHub,
   tidak perlu kartu kredit untuk free tier)
2. Klik **New Project** → **Deploy from GitHub repo**
3. Pilih repository yang sudah di-push tadi
4. Railway akan otomatis mendeteksi `Dockerfile` dan build dari situ
5. Buka tab **Variables**, tambahkan environment variable:
   - Key: `TELEGRAM_BOT_TOKEN`
   - Value: token dari BotFather di langkah 1
6. Klik **Deploy**

Setelah deploy selesai (biasanya 1-3 menit), bot akan otomatis berjalan
24/7. Buka Telegram, cari bot kamu, kirim pesan test sesuai format di atas.

### 4. Cek Log Kalau Ada Error

Di dashboard Railway, buka tab **Deployments** → klik deployment yang
aktif → lihat **Logs**. Kalau ada error, biasanya muncul detail pesannya
di sini.

---

## Struktur File

| File | Fungsi |
|---|---|
| `bot.py` | Logic utama bot: parsing pesan, hitung total, render PDF |
| `invoice_template.html` | Template desain invoice (logo, warna, layout) |
| `requirements.txt` | Daftar library Python yang dibutuhkan |
| `Dockerfile` | Instruksi build environment (termasuk library sistem untuk PDF) |

## Mengubah Data Tetap (Sender / Payment Info)

Sender name, email, dan info pembayaran sudah di-hardcode di dalam
`invoice_template.html`. Kalau mau ubah, edit langsung bagian:

```html
<div class="contact">
    Steven &nbsp; +61 414 776 207<br>
    samudraaquaterra@gmail.com
</div>
```

dan

```html
<div class="payment">
    ...
    <div class="row"><div class="k">Account Name:</div><div class="v">Suwito Ngaharjo</div></div>
    ...
</div>
```

Setelah edit, push ulang ke GitHub — Railway otomatis re-deploy.
