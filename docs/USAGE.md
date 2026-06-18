# Kullanım Kılavuzu

Kurulum sonrası DeepSeek V4'ü Claude Code ile nasıl kullanacağınızı, alias tanımlamayı ve karşılaşabileceğiniz sorunları bu belgede bulabilirsiniz.

Kurulum henüz yapmadıysanız: [README.md](../readme.md) dosyasındaki Hızlı Kurulum bölümüne bakın.

---

## İçindekiler

- [İlk Kullanım](#ilk-kullanım)
- [Günlük Kullanım Seçenekleri](#günlük-kullanım-seçenekleri)
- [Pratik Kullanım Örnekleri](#pratik-kullanım-örnekleri)
- [Ayar Dosyası Konumları](#ayar-dosyası-konumları)
- [API Anahtarını Değiştirme veya Yeniden Kurulum](#api-anahtarını-değiştirme-veya-yeniden-kurulum)
- [Sorun Giderme](#sorun-giderme)
- [Maliyet Karşılaştırması](#maliyet-karşılaştırması)

---

## İlk Kullanım

### Tek Kullanımlık Komut

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Bana auth, JWT ve testler içeren bir REST API yap"
```

### Doğrulama Testi

Kurulumun doğru çalıştığını doğrulamak için:

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --debug-file /tmp/check.log \
  --model sonnet \
  "Şunu cevapla: SWAP_TEST"

grep "API REQUEST" /tmp/check.log | head -1
```

Çıktıda `/anthropic/v1/messages` görmelisiniz.

---

## Günlük Kullanım Seçenekleri

### Seçenek A: Her Komut için Manuel Bayraklar

Her Claude Code çağrısında bayrakları belirtin:

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Bu kodu optimize et"
```

### Seçenek B: Takma Ad (Alias) Kullanın

Shell konfigürasyonunuza (`.zshrc`, `.bashrc`, PowerShell profili) takma ad ekleyin:

**Linux / macOS (.zshrc veya .bashrc):**

```bash
alias claude-cheap='claude --bare --settings ~/.config/mg-deepseek/claude-deepseek-settings.json --model sonnet'
```

**Windows PowerShell ($PROFILE):**

```powershell
function claude-cheap {
    claude --bare --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" --model sonnet $args
}
```

Kullanım:

```bash
# DeepSeek V4 Flash ile çalıştır
claude-cheap "Bu kodu yeniden düzenle"

# Normal Claude Code (varsayılan arka uç)
claude "Zor problem"
```

### Seçenek C: Çoklu Terminal Kullanımı

Aynı anda iki terminal açıp farklı arka uçları kullanın:

| Terminal | Komut | Arka Uç |
|----------|-------|---------|
| Terminal 1 | `claude --model opus "Sistem tasarımı yap"` | Varsayılan (Anthropic/Vertex/Bedrock) |
| Terminal 2 | `claude-cheap "Kod yaz"` | DeepSeek V4 Flash |

Farklı ayar kaynakları kullanıldığı için çakışma olmaz.

---

## Pratik Kullanım Örnekleri

```bash
# Kod yazma
claude-cheap "React ile bir todo list bileşeni yap"

# Kod inceleme
claude-cheap "Bu dosyayı incele ve hataları düzelt"

# Test yazma
claude-cheap "API için unit testler yaz"

# Refactoring
claude-cheap "Bu kodu temizle ve optimize et"
```

---

## Ayar Dosyası Konumları

| Platform | Ayar Dosyası | API Anahtarı |
|----------|--------------|--------------|
| Linux / macOS | `~/.config/mg-deepseek/claude-deepseek-settings.json` | `~/.config/mg-deepseek/key.env` |
| Windows | `C:\Users\<KullanıcıAdı>\.config\mg-deepseek\claude-deepseek-settings.json` | `C:\Users\<KullanıcıAdı>\.config\mg-deepseek\key.env` |

---

## API Anahtarını Değiştirme veya Yeniden Kurulum

### Yöntem 1: Installer'ı Tekrar Çalıştırın

**Linux / macOS:**

```bash
./installer/setup.sh
```

**Windows:**

```powershell
python installer\setup.py
```

Mevcut kurulum tespit edilirse şu seçenekler sunulur:

1. **Geçersiz kıl** — Eski dosyalar `.backup` uzantısıyla yedeklenir, yeni API anahtarı ile yeniden oluşturulur
2. **Koru** — Hiçbir değişiklik yapılmadan çıkılır
3. **Manuel talimatlar** — Manuel kurulum adımları gösterilir

Yedeklenen dosyalar:

- `key.env` → `key.env.backup`
- `claude-deepseek-settings.json` → `claude-deepseek-settings.json.backup`

### Manuel Değişiklik

1. Ayar dosyasını açın:
   - **Linux/macOS:** `~/.config/mg-deepseek/key.env`
   - **Windows:** `%USERPROFILE%\.config\mg-deepseek\key.env`
2. Yeni API anahtarını girin:

   ```bash
   export DEEPSEEK_API_KEY="sk-yeni-anahtar"
   ```

   > **Windows notu:** Windows'ta API anahtarı `key.env` yerine `claude-deepseek-settings.json` içinde tutulur. Detaylar için [MANUAL_INSTALL_WINDOWS.md](MANUAL_INSTALL_WINDOWS.md) dosyasına bakın.

3. Dosyayı kaydedin

---

## Sorun Giderme

### "Auth conflict" uyarısı

Claude Code hem ortam tokeni hem de OAuth girişi görüyor.

**Çözüm:** Komutta `--bare` bayrağının bulunduğundan emin olun.

### Hala Anthropic yanıtları alıyorum

Doğrulama testini çalıştırın:

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --debug-file /tmp/check.log \
  --model sonnet \
  "test"

grep "API REQUEST" /tmp/check.log
```

| URL İçeriği | Arka Uç |
|-------------|---------|
| `projects/.../publishers/anthropic` | Vertex |
| `bedrock-runtime` | AWS Bedrock |
| `/anthropic/v1/messages` | DeepSeek (doğru) |

Doğru URL'yi görmüyorsanız, ayar dosyasındaki boş-dizgi anahtarlarını kontrol edin.

### Model adı hatası

`deepseek-v4-pro` gibi doğrudan model adları reddediliyor.

**Çözüm:** Her zaman `sonnet` veya `opus` kullanın. DeepSeek bunları otomatik olarak kendi modellerine eşler.

---

## Maliyet Karşılaştırması

| Model | Tahmini Maliyet | Kullanım Alanı |
|-------|-----------------|----------------|
| Claude Opus | Yüksek | Karmaşık problemler |
| Claude Sonnet | Orta | Genel kodlama |
| DeepSeek V4 Flash | Düşük | Günlük kodlama |
| DeepSeek V4 Pro | Düşük | Düşünme süreci gerektiren görevler |

**Tavsiye:** Günlük kodlama için DeepSeek V4 Flash kullanın; kritik ve karmaşık görevler için varsayılan arka ucunuzu kullanın.

---

[@Liarhack](https://tahribat.com/@Liarhack) tarafından Tahribat.com üyeleri için yapılmıştır.
