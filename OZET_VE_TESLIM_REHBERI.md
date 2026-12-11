# Group02 — CSE 301 Proje Part 2 Özet ve Teslim Rehberi

Bu dosya **sadece kendi takibiniz içindir** (Blackboard'a yüklenmeyecek).

---

## 1. Blackboard'a Yüklenecek Dosyalar (Son Tarih: 13 Aralık 2026 Pazar 23:59)

1. **Rapor 2 Alanına:** `Group02_Part2_Report.pdf`
2. **Proje Kodu Alanına:** `Group02_Part2_Code.zip`

> **Not:** Video demo şu an yüklenmeyecek. Video demo alanı **13 Aralık Pazar 23:59'da** (Rapor 2 deadline'ında) Blackboard'da açılacak ve videoda istenenler o zaman duyurulacak.

---

## 2. Genel Proje Özeti (Video Demo'da Anlatmak İçin)

- **Proje:** Hotel Chain Reservation System (**Group02**)
- **Grup Üyeleri:**
  - Emre Ayan (230610049)
  - Düha Tutal (230610012)
  - Kerem Bilginer (230610014)
  - Emirhan Çoban (230610001)
  - Kardelen Bayraktar (230610053)
- **Teknoloji / Ortam:** PHP 8.2 + Apache 2.4 + MariaDB 10.11 (Docker Compose ile tek komutla çalışır)
- **Veritabanı (`hotel_chain_db`):** 14 tablo (her tabloda en az 100 satır), **22 Stored Procedure**, **5 Trigger**
- **Canlı Adres:** `http://localhost:8085/login.php`
- **Demo Hesapları (Hepsinin şifresi: `Demo@2026`):**
  - **Admin** (Account Type: `Staff`): `anna.simsek4`
  - **Receptionist** (Account Type: `Staff`): `emma.brown1`
  - **Guest** (Account Type: `Guest`): `mehmetkorkmaz1`

---

## 3. Hoca Ne İstedi vs. Biz Ne Yaptık?

| Hocanın İsteri | Bizim Yaptığımız |
|---|---|
| Çok sayfalı PHP/MySQL web uygulaması + Session, Login/Logout & Aktivite Takibi | `login.php`, `register.php`, `logout.php`, `index.php`, `rooms.php`, `reservations.php`, `reservation_detail.php`, `reviews.php`, `admin_reports.php`. Session'da `user_id`, `role`, `login_time`, `last_activity`, `page_views` tutuluyor; rol kontrolü (`RBAC`) her sayfada aktif. |
| En az 3 kullanıcı rolü | 3 rol eksiksiz çalışıyor: `Admin`, `Receptionist`, `Guest`. |
| En az 15 sorgu, TAMAMI Stored Procedure ile çağrılacak | **22 Stored Procedure** yazıldı. PHP tarafında tek bir ham SQL sorgusu yok; tüm işlemler `call_sp()` üzerinden `CALL sp_...(...)` ile çalışıyor. |
| En az 7 sorguda 3+ tablo JOIN | **9 Stored Procedure** 3 ile 6 arasında tabloyu `JOIN` ediyor. |
| En az 3 Trigger | **5 Trigger** yazıldı: çakışan oda rezervasyonunu engelleme, oda/servis eklenince `total_amount` otomatik güncelleme, fazla/iptal rezervasyona ödeme engeli, sadece `completed` konaklamaya yorum izni. |
| 1 adet kompleks JOIN + GROUP BY sorgusu + gerçek ekran görüntülü analiz | `sp_report_hotel_performance`: **6 tablo JOIN + GROUP BY + HAVING** ile otel bazlı doluluk %, faturalanan/tahsil edilen gelir ve ortalama puan hesabı (Rapor Section 4). |
| DB'de değişiklik yapan en az 5 fonksiyonun gerçek ekran görüntüleri + derinlemesine DB analizi | Canlı sistemde 5 fonksiyon uçtan uca çalıştırılıp **Önce/Sonra UI + MariaDB** ekran görüntüleri alındı (Rapor Section 3): (1) Rezervasyon oluşturma, (2) Ekstra servis ekleme, (3) Check-in/Check-out, (4) Ödeme kaydı, (5) Yorum ekleme. |
| Veri trafiğini azaltmaya yönelik Efficiency Study | Canlı DB üzerinde Naive (`SELECT *`) vs. Optimized (`Stored Procedure + projection + pagination`) kıyaslaması yapıldı: **%96.85 – %99.94** veri trafiği azalması ölçüldü (Rapor Section 5, Table 4). |
| Grup üyelerinin katkısı + her kod dosyasında ad/soyad/numara | Raporda hem her bölüm sonunda hem **Section 6**'da ayrı tablo ile herkesin katkısı (%20'şer) yazıldı. Tüm PHP/SQL/Docker dosyalarının başında 5 üyenin ad-soyad ve öğrenci numaraları yer alıyor. |
| İki ayrı teslimat (Group ID'li isimlendirme) | `Group02_Part2_Report.pdf` ve `Group02_Part2_Code.zip` hazır. |

---

## 4. Video Demo İçin Uygulamayı Tekrar Başlatma (Gerekirse)

Bilgisayarı kapatıp açtığınızda uygulamayı tekrar ayağa kaldırmak için `Group02_Part2` klasöründe terminal açıp şu komutu çalıştırmanız yeterli:

```bash
docker compose up -d
```

Ardından tarayıcıda `http://localhost:8085/login.php` adresine girerek tüm rolleri canlı gösterebilirsiniz.
