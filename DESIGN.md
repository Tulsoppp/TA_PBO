# DESIGN.md — NiceAdmin Design System & Replication Guide

Dokumen ini mendefinisikan sistem desain lengkap dari template **NiceAdmin** (berbasis Bootstrap v5.2.3) agar dapat direplikasi secara konsisten ke proyek lain (baik menggunakan HTML/CSS murni, Bootstrap, Tailwind CSS, maupun framework seperti React/Vue/Next.js).

---

## 1. Identitas & Karakter Visual

- **Gaya Utama**: *Clean Light Enterprise Admin Dashboard* — antarmuka terang berlatar biru sangat pucat (`#f6f9ff`) dengan kartu putih bersih (`#ffffff`) dan bayangan biru navy lembut (`rgba(1, 41, 112, 0.1)`).
- **Hierarki Warna**: Kontras utama bertumpu pada **Deep Navy (`#012970`)** untuk judul, brand, dan navigasi pasif, dipadukan dengan **Indigo Blue (`#4154f1`)** untuk aksi utama, link, dan state aktif.
- **Kepadatan Layout**: Terstruktur, lapang, dengan margin kartu `30px` dan padding konten utama `20px 30px` di desktop.

---

## 2. Design Tokens

### 2.1 Palet Warna

#### Warna Inti & Permukaan (Brand & Surfaces)
| Token | Hex / RGBA | Penggunaan |
| :--- | :--- | :--- |
| `--bg-canvas` | `#f6f9ff` | Background utama `body`, hover dropdown/sidebar, accordion terbuka |
| `--bg-surface` | `#ffffff` | Background Header, Sidebar, Card, Dropdown Menu |
| `--color-primary` | `#4154f1` | Aksen utama, link, nav aktif, tombol back-to-top, fokus form kontak, judul FAQ, angka 404 |
| `--color-primary-hover` | `#717ff5` | Hover tautan teks (`a:hover`) |
| `--color-primary-btn-hover` | `#6776f4` | Hover `.back-to-top` |
| `--color-primary-submit-hover` | `#5969f3` | Hover tombol submit `.php-email-form` |
| `--color-navy` | `#012970` | Logo text, Page Title (`h1`), Card Title, Sidebar item pasif, Footer text, Header icons |
| `--color-navy-dark` | `#2c384e` | Nama profil (`.profile-card h2`), teks tab non-aktif (`.nav-tabs-bordered`) |

#### Warna Teks & Netral (Typography & Muted)
| Token | Hex / RGBA | Penggunaan |
| :--- | :--- | :--- |
| `--text-body` | `#444444` | Teks default `body`, footer dropdown, judul item pesan |
| `--text-muted-blue` | `#899bbd` | Subjudul card (`card-title span`), breadcrumb, sidebar `.nav-heading`, ikon sidebar pasif |
| `--text-slate-blue` | `#798eb3` | Teks `.card-header` dan `.card-footer` |
| `--text-breadcrumb-active` | `#51678f` | Breadcrumb aktif/hover, background tombol halaman 404 |
| `--text-accordion` | `#3e4f6f` | Isi `.accordion-flush`, hover tombol 404 |
| `--text-faq` | `#6980aa` | Paragraf pada halaman FAQ |
| `--text-secondary-gray` | `#777777` | Ringkasan berita (`.news p`) |
| `--text-timestamp` | `#919191` | Subteks & timestamp notifikasi/pesan |
| `--text-label-muted` | `#888888` | Label waktu pada timeline aktivitas |
| `--text-icon-label` | `#666666` | Label nama ikon pada halaman daftar ikon |
| `--icon-subtle` | `#aab7cf` | Thumb scrollbar sidebar, ikon filter card (`...`), header dropdown filter |

#### Border & Garis Pemisah
| Token | Hex / RGBA | Penggunaan |
| :--- | :--- | :--- |
| `--border-card` | `#ebeef4` | Border `.card-header`, `.card-footer`, `.accordion-item`, garis bawah `.nav-tabs-bordered` |
| `--border-footer` | `#cddfff` | `border-top` pada `#footer` |
| `--border-dropdown-arrow` | `#eaedf1` | Border panah atas dropdown (`.dropdown-menu-arrow::before`) |
| `--border-dropdown-divider` | `#a5c5fe` | Warna `.dropdown-divider` |
| `--border-timeline` | `#eceefe` | Garis vertikal timeline aktivitas (`.activite-label::before`) |
| `--border-search` | `rgba(1, 41, 112, 0.2)` | Border default input search bar |
| `--border-search-focus` | `rgba(1, 41, 112, 0.3)` | Border hover/focus input search bar |

#### Warna Semantik & KPI Cards
| Kategori | Warna Teks / Ikon | Background Soft / Light |
| :--- | :--- | :--- |
| **Sales Card** | `#4154f1` | `#f6f6fe` (juga dipakai sebagai `thead` tabel dashboard) |
| **Revenue Card** | `#2eca6a` | `#e0f8e9` |
| **Customers Card** | `#ff771d` | `#ffecdf` |
| **Primary Light** | Bootstrap `#0d6efd` | `#cfe2ff` (`.bg-primary-light`) |
| **Secondary Light** | Bootstrap `#6c757d` | `#e2e3e5` (`.bg-secondary-light`) |
| **Success Light** | Bootstrap `#198754` | `#d1e7dd` (`.bg-success-light`) |
| **Danger Light** | Bootstrap `#dc3545` | `#f8d7da` (`.bg-danger-light`) |
| **Warning Light** | Bootstrap `#ffc107` | `#fff3cd` (`.bg-warning-light`) |
| **Info Light** | Bootstrap `#0dcaf0` | `#cff4fc` (`.bg-info-light`) |
| **Dark Light** | Bootstrap `#212529` | `#d3d3d4` (`.bg-dark-light`) |
| **Form Feedback (Contact)** | `#ffffff` | Error: `#ed3c0d` / Success: `#18d26e` |

> **Catatan Bootstrap 5.2.3**: Komponen standar seperti `.btn-primary`, `.badge.bg-primary`, `.form-control:focus` menggunakan warna bawaan Bootstrap (`#0d6efd`, `#198754`, `#ffc107`, `#dc3545`, `#0dcaf0`), sementara elemen kustom NiceAdmin menggunakan `#4154f1`. Saat mereplikasi di proyek baru, Anda dapat menyelaraskan `--bs-primary` ke `#4154f1` atau memisahkan keduanya sesuai kebutuhan.

---

### 2.2 Tipografi

Template ini mengombinasikan **3 Google Fonts** dengan peran masing-masing:

```html
<link href="https://fonts.gstatic.com" rel="preconnect">
<link href="https://fonts.googleapis.com/css?family=Open+Sans:300,300i,400,400i,600,600i,700,700i|Nunito:300,300i,400,400i,600,600i,700,700i|Poppins:300,300i,400,400i,500,500i,600,600i,700,700i" rel="stylesheet">
```

| Elemen | Font Family | Ukuran (`font-size`) | Ketebalan (`font-weight`) | Warna |
| :--- | :--- | :--- | :--- | :--- |
| **Body / Default** | `"Open Sans", sans-serif` | `16px` (`1rem`, line-height `1.5`) | `400` | `#444444` |
| **Heading (`h1`–`h6`)** | `"Nunito", sans-serif` | Skala Bootstrap / spesifik komponen | `500`–`700` | `#012970` / `#2c384e` |
| **Logo Text (`.logo span`)** | `"Nunito", sans-serif` | `26px` | `700` | `#012970` |
| **Page Title (`.pagetitle h1`)** | `"Nunito", sans-serif` | `24px` | `600` | `#012970` |
| **Breadcrumb** | `"Nunito", sans-serif` | `14px` | `600` | `#899bbd` (aktif `#51678f`) |
| **Card Title (`.card-title`)** | `"Poppins", sans-serif` | `18px` | `500` | `#012970` |
| **Card Subtitle (`.card-title span`)** | `"Poppins", sans-serif` | `14px` | `400` | `#899bbd` |
| **KPI Metric (`.info-card h6`)** | `"Nunito", sans-serif` | `28px` | `700` | `#012970` |
| **Alert Heading** | `"Poppins", sans-serif` | `20px` | `500` | Inherit alert |
| **Sidebar Group Heading** | `"Open Sans", sans-serif` | `11px` (`uppercase`) | `600` | `#899bbd` |
| **Sidebar Link** | `"Open Sans", sans-serif` | `15px` (sub-item `14px`) | `600` | `#4154f1` / `#012970` |
| **Table / Activity / News / Footer** | `"Open Sans", sans-serif` | `14px` (credits `13px`) | `400`–`600` | `#444444` / `#012970` |
| **Error 404 Hero (`h1`)** | `"Nunito", sans-serif` | `180px` (`line-height: 150px`) | `700` | `#4154f1` |

---

### 2.3 Elevasi (Box Shadows) & Border Radius

#### Shadows (Semua berbasis rona Navy `#012970`)
- **Card**: `0px 0 30px rgba(1, 41, 112, 0.1)`
- **Header**: `0px 2px 20px rgba(1, 41, 112, 0.1)`
- **Sidebar**: `0px 0px 20px rgba(1, 41, 112, 0.1)`
- **Dropdown Menu**: `0 5px 30px 0 rgba(82, 63, 105, 0.2)`
- **Search Input Hover/Focus**: `0 0 10px 0 rgba(1, 41, 112, 0.15)`
- **Mobile Search Bar**: `0px 0px 15px 0px rgba(1, 41, 112, 0.1)`

#### Border Radius
- **Card / Thumbnail Berita & Produk**: `5px`
- **Sidebar Nav Link / Dropdown Menu / Back-to-Top / Tombol Submit**: `4px`
- **Search Input**: `3px`
- **Bootstrap Default (`.form-control`, `.btn`)**: `0.375rem` (`6px`)
- **Contact Form Input (`.php-email-form`)**: `0px` (kotak tegas)
- **Avatar, KPI Icon Container, Activity Dot**: `50%` (`rounded-circle`)

---

## 3. Arsitektur Layout & Responsivitas

### 3.1 Struktur App Shell (Dashboard & Halaman Internal)

```text
+-----------------------------------------------------------------------+
| #header (.header.fixed-top)  h: 60px | z-index: 997 | bg: #fff        |
| [Logo (280px)] [≡ Toggle] [Search Bar (min-w: 360px)]   [🔔] [💬] [👤] |
+--------------------+--------------------------------------------------+
| #sidebar           | #main (.main)                                    |
| w: 300px           | margin-top: 60px                                 |
| top: 60px          | margin-left: 300px (>=1200px)                    |
| bottom: 0          | padding: 20px 30px (>=1200px) / 20px (<1200px)   |
| z-index: 996       |                                                  |
| bg: #fff           |  .pagetitle (h1 24px + .breadcrumb)              |
| padding: 20px      |  section.section (Bootstrap 12-col grid)         |
|                    |    - Dashboard: col-lg-8 (kiri) + col-lg-4 (kanan)|
|                    +--------------------------------------------------+
|                    | #footer (.footer)                                |
|                    | margin-left: 300px (>=1200px) | py: 20px         |
|                    | border-top: 1px solid #cddfff                    |
+--------------------+--------------------------------------------------+
```

### 3.2 Breakpoint & Perilaku Responsif

| Breakpoint | Perilaku Layout |
| :--- | :--- |
| **`>= 1200px` (Desktop)** | `.logo` lebar `280px`; `#sidebar` tampil permanen di `left: 0`; `#main` dan `#footer` memiliki `margin-left: 300px` dan `#main` padding `20px 30px`. Jika `body` memiliki class `.toggle-sidebar`, sidebar bergeser ke `left: -300px` dan `#main`/`#footer` menjadi `margin-left: 0`. |
| **`<= 1199px` (Tablet & Mobile)** | `#sidebar` tersembunyi di `left: -300px` secara default; `#main` dan `#footer` `margin-left: 0` dengan padding `20px`. Klik tombol `.toggle-sidebar-btn` menambah `.toggle-sidebar` pada `body` sehingga sidebar muncul overlay ke `left: 0`. `.search-bar` berubah menjadi bar melayang (`position: fixed`, muncul saat `.search-bar-show` aktif di `top: 60px`). |
| **`>= 768px`** | Dropdown menampilkan panah segitiga di kanan atas (`.dropdown-menu-arrow::before`). |
| **`< 992px`** | Kolom dashboard `col-lg-8` dan `col-lg-4` menumpuk vertikal (`100%`). |

### 3.3 Layout Khusus (Auth & Error Pages)
Halaman `pages-login.html`, `pages-register.html`, dan `pages-error-404.html` **tidak memakai `#header`, `#sidebar`, maupun `#footer`**:
- Menggunakan wrapper `<main><div class="container"><section class="section min-vh-100 d-flex flex-column align-items-center justify-content-center py-4">`.
- Form auth ditempatkan di `col-lg-4 col-md-6`, didahului logo terpusat di atas `.card`, dan blok `.credits` di bawah `.card`.

---

## 4. Spesifikasi Komponen UI

### 4.1 Header & Navigasi Atas
- **Tinggi**: `60px`, putih, `box-shadow: 0px 2px 20px rgba(1, 41, 112, 0.1)`.
- **Logo**: Gambar `max-height: 26px`, `margin-right: 6px`, teks `26px` bold `#012970` (disembunyikan di mobile dengan `d-none d-lg-block`).
- **Tombol Toggle Sidebar**: Ikon `bi-list` ukuran `32px`, warna `#012970`, `padding-left: 10px`.
- **Search Bar**: Input tinggi ~`36px` (`padding: 7px 38px 7px 8px`), `font-size: 14px`, ikon search ditarik ke dalam input dengan `margin-left: -30px`.
- **Action Icons**: Ukuran `22px`, `margin-right: 25px`, badge angka (`.badge-number`) diposisikan absolut `inset: -2px -5px auto auto`, `font-size: 12px`, `padding: 3px 6px`.
- **Profile Trigger**: Avatar `max-height: 36px` (`rounded-circle`), label nama `14px` `font-weight: 600`.
- **Dropdown Menu**: Tanpa border (`border: 0`), `border-radius: 4px`, animasi `dropdown-animate` (`0.2s` fade-in), item padding `10px 15px`, hover `#f6f9ff`.

### 4.2 Sidebar Navigasi
- **Container**: Lebar `300px`, padding `20px`, scrollbar tipis `5px` warna `#aab7cf`.
- **Nav Link (Aktif / Terbuka)**: `background: #f6f9ff`, `color: #4154f1`, `padding: 10px 15px`, `border-radius: 4px`, `font-size: 15px`, `font-weight: 600`. Ikon `16px` dengan `margin-right: 10px`.
- **Nav Link (`.collapsed` / Pasif)**: `background: #fff`, `color: #012970`, ikon berwarna `#899bbd`.
- **Submenu Accordion (`.nav-content`)**: Item `14px`, `padding: 10px 0 10px 40px`, ikon bullet `6px` (`bi-circle`). Saat `.active`, teks `#4154f1` dan ikon terisi `#4154f1`. Chevron kanan berputar `180deg` saat terbuka (`transition: transform 0.2s ease-in-out`).

### 4.3 Card & Dashboard Widgets
- **Base Card (`.card`)**: `border: none`, `border-radius: 5px`, `margin-bottom: 30px`, `box-shadow: 0px 0 30px rgba(1, 41, 112, 0.1)`.
- **Card Body**: `padding: 0 20px 20px 20px` (dengan `.card-title` memiliki `padding: 20px 0 15px 0`).
- **Card Filter Menu (`.dashboard .filter`)**: Posisi absolut `top: 15px; right: 0`, ikon `bi-three-dots` warna `#aab7cf` (hover `#4154f1`).
- **KPI Info Card (`.info-card`)**:
  - Lingkaran ikon `.card-icon`: `64px x 64px`, `font-size: 32px`, `rounded-circle`.
  - Angka metrik (`h6`): `28px`, bold `700`, `#012970`.
  - Indikator persentase: `.small.pt-1.fw-bold` dengan `.text-success` atau `.text-danger` + keterangan `.text-muted.small`.
- **Timeline Aktivitas (`.activity`)**:
  - Flex horizontal: `.activite-label` (`min-width: 64px`, warna `#888`), titik status `.activity-badge` (`font-size: 11px`, `border: 3px solid #fff`), garis vertikal pseudo-element lebar `4px` warna `#eceefe` di `right: -11px`, dan `.activity-content` (`padding-left: 10px; padding-bottom: 20px`).
- **News & Updates (`.news`)**:
  - Thumbnail `width: 80px`, `float: left`, `border-radius: 5px`. Judul dan paragraf memiliki `margin-left: 95px`.

### 4.4 Tabel & DataTables
- Header tabel dashboard (`.recent-sales` & `.top-selling`): `background: #f6f6fe`, `border: 0`.
- Menggunakan `.table.table-borderless` untuk tampilan bersih tanpa garis grid vertikal.
- Tabel interaktif menambahkan class `.datatable` (diinisialisasi oleh `simple-datatables`) yang menyediakan kontrol pencarian, *entries per page*, sorting, dan pagination.
- Status baris menggunakan `.badge` pill/kotak (`bg-success`, `bg-warning`, `bg-danger`).

### 4.5 Tabs, Accordion & Forms
- **Bordered Tabs (`.nav-tabs-bordered`)**: Border bawah `2px solid #ebeef4`; tab aktif menggunakan `border-bottom: 2px solid #4154f1` dan teks `#4154f1` (`margin-bottom: -2px`).
- **Accordion**: `.accordion-item` berborder `1px solid #ebeef4`; tombol aktif memiliki background `#f6f9ff` dan teks `#012970` (atau tanpa background dan teks `#4154f1` pada `.accordion-flush`). Fokus outline & box-shadow dihilangkan (`box-shadow: none`).
- **Validasi Form**: Menggunakan `.needs-validation` + `novalidate`, memicu `.was-validated` via JavaScript saat submit.

### 4.6 Tombol Back-to-Top
- Fixed `right: 15px; bottom: 15px`, ukuran `40px x 40px`, `background: #4154f1`, ikon putih `24px`, `border-radius: 4px`. Muncul dengan transisi `0.4s` saat `window.scrollY > 100`.

---

## 5. Visualisasi Data & Ekosistem Vendor

Untuk replikasi penuh, NiceAdmin menggunakan dependensi berikut (tersedia di `assets/vendor/`):
- **CSS & UI Core**: Bootstrap v5.2.3
- **Ikon**: Bootstrap Icons (utama di seluruh shell & dashboard), Boxicons, Remixicon
- **Charts**:
  - **ApexCharts** (Area/Line chart utama di dashboard — palet series: `['#4154f1', '#2eca6a', '#ff771d']`, gradient fill `opacityFrom: 0.3` -> `opacityTo: 0.4`, curve `smooth`, stroke width `2`, toolbar `false`)
  - **ECharts** (Radar chart Budget Report & Donut chart Website Traffic dengan `min-height: 400px` dan class `.echart` untuk auto-resize via `ResizeObserver`)
  - **Chart.js** (Opsi chart tambahan)
- **Data Table**: Simple-DataTables (`assets/vendor/simple-datatables`)
- **Rich Text Editors**: Quill (`snow` & `bubble` theme) dan TinyMCE

---

## 6. Panduan Replikasi Cepat (Cheat Sheet CSS / Tailwind)

### Opsi A: CSS Variables Siap Pakai (`tokens.css`)
```css
:root {
  /* Fonts */
  --font-sans: "Open Sans", sans-serif;
  --font-heading: "Nunito", sans-serif;
  --font-card-title: "Poppins", sans-serif;

  /* Colors */
  --bg-canvas: #f6f9ff;
  --bg-surface: #ffffff;
  --bg-table-head: #f6f6fe;
  --color-primary: #4154f1;
  --color-primary-hover: #717ff5;
  --color-navy: #012970;
  --color-navy-dark: #2c384e;
  --color-text: #444444;
  --color-muted: #899bbd;
  --color-border: #ebeef4;
  --color-footer-border: #cddfff;

  /* KPI Colors */
  --kpi-sales-fg: #4154f1;
  --kpi-sales-bg: #f6f6fe;
  --kpi-revenue-fg: #2eca6a;
  --kpi-revenue-bg: #e0f8e9;
  --kpi-customers-fg: #ff771d;
  --kpi-customers-bg: #ffecdf;

  /* Layout */
  --header-height: 60px;
  --sidebar-width: 300px;

  /* Radii & Shadows */
  --radius-card: 5px;
  --radius-control: 4px;
  --shadow-card: 0px 0 30px rgba(1, 41, 112, 0.1);
  --shadow-header: 0px 2px 20px rgba(1, 41, 112, 0.1);
  --shadow-sidebar: 0px 0px 20px rgba(1, 41, 112, 0.1);
  --shadow-dropdown: 0 5px 30px 0 rgba(82, 63, 105, 0.2);
}
```

### Opsi B: Mapping Tailwind CSS (Jika Proyek Baru Menggunakan Tailwind)
- **Canvas**: `bg-[#f6f9ff] text-[#444444] font-['Open_Sans',sans-serif]`
- **Header**: `fixed top-0 inset-x-0 h-[60px] bg-white z-[997] shadow-[0_2px_20px_rgba(1,41,112,0.1)]`
- **Sidebar**: `fixed top-[60px] left-0 bottom-0 w-[300px] bg-white p-5 z-[996] shadow-[0_0_20px_rgba(1,41,112,0.1)]`
- **Main Container**: `mt-[60px] xl:ml-[300px] p-5 xl:px-[30px]`
- **Card**: `bg-white rounded-[5px] border-0 mb-[30px] shadow-[0_0_30px_rgba(1,41,112,0.1)]`
- **Card Title**: `font-['Poppins',sans-serif] text-[18px] font-medium text-[#012970]`
- **Page Title**: `font-['Nunito',sans-serif] text-[24px] font-semibold text-[#012970]`
- **Sidebar Active Item**: `bg-[#f6f9ff] text-[#4154f1] font-semibold text-[15px] px-[15px] py-[10px] rounded-[4px]`

---

## 7. Checklist Implementasi di Proyek Baru

1. **Muat Google Fonts** (`Open Sans`, `Nunito`, `Poppins`) di `<head>` sebelum stylesheet utama.
2. **Terapkan App Shell**: Header fixed `60px`, Sidebar fixed `300px` dengan breakpoint toggle di `1200px`, dan `#main` dengan `margin-top: 60px` + transisi `0.3s`.
3. **Hilangkan border default card** dan gunakan `box-shadow: 0px 0 30px rgba(1, 41, 112, 0.1)` serta `border-radius: 5px`.
4. **Gunakan 3 hierarki tipografi**: `Nunito` untuk heading & branding (`#012970`), `Poppins` untuk judul card (`18px`), dan `Open Sans` untuk isi konten (`#444444`).
5. **Terapkan skema chart & KPI**: `#4154f1` (biru/indigo), `#2eca6a` (hijau), `#ff771d` (oranye) dengan background lingkaran pastel masing-masing (`#f6f6fe`, `#e0f8e9`, `#ffecdf`).
6. **Gunakan halaman auth terpusat** (`min-vh-100` tanpa header/sidebar) untuk login dan registrasi.
