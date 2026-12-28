# Gift Icon + Public OBS Overlay

## Pengaturan di VoxelLive

Jalankan VoxelLive, lalu buka halaman lokal berikut:

- Android: `http://127.0.0.1:8766/gift-overlay-settings` pada browser/WebView di perangkat yang sama.
- Windows: `http://127.0.0.1:8766/gift-overlay-settings` pada browser di laptop yang menjalankan VoxelLive.

Atur alamat HTTPS Cloudflare Worker, kemudian tambahkan aturan Gift dengan Gift ID/nama, icon HTTPS, Custom Text, pilihan nama pengirim, dan opsi **Show Gift Information**.

## Font overlay

- Custom Text: Minecraft Ten v2.
- Sender (`By ...`): Minecraft Seven v2.

Worker memuat kedua WOFF2 dari domain resmi Minecraft saat overlay dibuka. File font tidak disalin atau didistribusikan ulang dalam repository. OBS Browser Source perlu koneksi internet. Bila font eksternal tidak dapat dimuat, CSS menggunakan fallback Arial/Helvetica.

## Deploy Cloudflare

Dari folder `public-overlay/`, gunakan Wrangler yang sudah login ke akun Cloudflare:

```bash
wrangler deploy
```

Worker menggunakan Durable Object bernama `OverlayRoom`; konfigurasi binding dan SQLite migration sudah ditulis di `wrangler.toml`. Setelah deploy, cek endpoint `/health` pada domain Worker. Salin origin HTTPS Worker ke halaman Gift Overlay Settings VoxelLive, lalu tekan **Create / Get Public URL**. Masukkan URL unik yang dihasilkan ke OBS sebagai Browser Source.

## Privasi dan batasan

Public Overlay URL memang dapat dibuka tanpa login untuk ditampilkan di OBS. URL tersebut hanya membaca tampilan Gift. Pengiriman event memerlukan write token privat yang disimpan dalam data lokal VoxelLive. Jangan membagikan write token.

Pengaturan ini disediakan sebagai halaman route terpisah (`/gift-overlay-settings`) di source ini. Kontrolnya belum dipasang langsung ke modal **Add Gift** pada dashboard legacy yang berada di dalam `app.imy`.
