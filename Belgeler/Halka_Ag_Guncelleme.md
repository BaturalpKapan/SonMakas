# SonMakas: ana halkaya bağlı yeni güzergâhlar

## Durum

C++ değişiklikleri ve harita yerleşimi tamamlandı. SonMakasEditor Win64 Development derlemesi başarılı. **24 Kasım 2026 saat 12:56'da harita kaydedildi, diskten yeniden açıldı ve yerleşim doğrulaması geçti.** Oyun içi sürüş testi yapılmadı.

Beş makas, altı otomatik spline bağlantısı, 70 yeni ray mesh parçası ve yedi ek zemin parçası yerleştirildi. Eski ana halkanın spline konumları ve teğetleri korunuyor. Editörün Map Check kontrolü sıfır hata ve sıfır uyarıyla geçti.

Betik, sınıf varsayılanlarını aktör örneklerine yazmadan kullanır. Zemin kopyalama tam editör gerektirdiği için sınırlı Python commandlet modu desteklenmez. Son başarılı uygulama açık editörde Python komutuyla yapıldı.

## Haritayı açma

Projede `/Game/Maps/TrainStatiton_Halka` haritasını aç. Yerleştirme zaten tamamlandı; betiği tekrar çalıştırmak gerekmez.

Uygulamadan önceki harita `Saved/HalkaAg20261123_Backup/20261124_125621` altında yedeklendi. Başarı raporu `Scripts/HalkaAg/applied_verified.json` dosyasında; editör kaydı `Saved/Logs/SonMakas.log` içindeki `NETWORK_APPLY_VERIFY_OK` satırındadır. Eski `/Game/Maps/TrainStatiton` haritası değiştirilmedi.

## Güzergâhlar

Mevcut ana halkanın beş kıvrımının spline geometrisi korunur. P5 zaten ana halka üzerinde olduğundan çıkışı ana hat üzerinden devam eder.

| Çıkış | Yeni güzergâh | Ağa dönüş |
| --- | --- | --- |
| P2 | Batıda geniş dönüş | P1/M01 öncesindeki düz hat |
| P3 | Güneyde uzun dış hat | M03 öncesindeki düz hat |
| P4 | Doğuda dış dönüş | P5 öncesindeki düz hat |
| M04 (eski K04) düz çıkışı | Kuzey dış hattı | M05 öncesindeki düz hat |
| M05 (eski K05) düz çıkışı | Batı dış hattı | P2 dönüşüyle ortak hat; ardından P1 |

M04 ve M05'in eski kıvrımları ana halkaya giden yan kol olarak kalır; düz ikinci çıkışları eklenir. Böylece beş makas aktörünün tamamı iki çıkışlı olur. Yeni hatlar yaklaşık 4,736 metre; 70 ray mesh parçası üretildi. Yeni güzergâhların altında mevcut düz zeminden ek parçalar oluşturulur.

`Halka_Ag_Plani.png` güzergâh çizimidir; oyun içi ekran görüntüsü değildir.

## Kod düzeni

| Sınıf | Klasör | Değişiklik |
| --- | --- | --- |
| MakasInfo | `Source/SonMakas/Railway/Switches` | Kök klasörden taşındı |
| TrackSwitchQTEWidget | `Source/SonMakas/UI` | Kök klasörden taşındı |
| TrackSplineConnector | `Source/SonMakas/Railway/Splines` | Yeni, makas olmayan bağlantı aktörü |
| TrainDetectionComponent | `Source/SonMakas/Railway/Detection` | Otomatik bağlantı modu ve yön kontrolü |

Sınıf isimleri korunur; include yolları güncellendi. `TrainMover.cpp/.h` değiştirilmedi. Yeni aktör spline ve yaklaşım alanını mevcut algılama/hareket sistemine verir. Makas veya QTE bileşeni taşımaz. Widget tasarımı ve mevcut butonların üst üste binmesi bu çalışmanın dışında bırakıldı.

P2 batı dönüşü iki otomatik spline aktörüne ayrılır. Aradaki 80 metrelik düz ortak bölümde hem P2 treni hem M05 dönüşünden gelen tren mevcut serbest hareketi kullanır. İlerideki ortak spline girişine girer; ortasından spline başlatılmaz. Toplam altı otomatik bağlantı aktörü kullanılır.

## Doğrulama

- C++ derlemesi başarılı.
- Plan üzerinde açık uç sayısı sıfır; amaçlanmayan merkez çizgisi kesişimi sıfır.
- Bütün hat uçları hedef hattın konumu ve teğetiyle örtüşüyor.
- Beş makasın 32 seçim kombinasyonunda her güzergâh ana ağa geri dönebiliyor.
- Ana halka spline planı ve TrainMover dosyalarının korunması kontrol edildi.
- Visual Studio proje dosyaları yeni kaynak yollarını içeriyor. Proje üretiminin son engine TargetInfo adımı bu oturumun yazma izni nedeniyle tamamlanamadı; bu durum başarılı C++ derlemesinden ayrı.
- Harita uygulama ve yeniden yükleme doğrulaması başarılı. Spline konumları/teğetleri, bağlantı aktörlerinin QTE taşımaması ve rayların kaydedilmesi kontrol edildi. Bu kontroller oyun içi sürüş testi değildir.

Yeni rayların GLB kaynakları `Assetler/Raylar/HalkaAg20261123`, yerleşim betiği ve verileri `Scripts/HalkaAg` altındadır. Yerleştirme sonrasında Unreal mesh varlıkları `/Game/Raylar/HalkaAg20261123` altında bulunur.
