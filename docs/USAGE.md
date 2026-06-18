<div align="center">

  <h1>DeepSeek Entegrasyonunu Kullanma</h1>

  *Kurulum, kullanım ve sorun giderme rehberi*

</div>

---

## 🚀 Kurulum

> Kurulum talimatları için ana [README](../README.md) dosyasına bakın.

### Hızlı Başlangıç

#### Linux/macOS
```bash
# Repo kök dizinindeyken
chmod +x installer/setup.sh
./installer/setup.sh
```

#### Windows
```powershell
# Çift tıklayarak veya komut satırından
installer\install.bat
```

**Kurulum sırasında sorulacaklar:**
- Kurulum yöntemi: Otomatik (önerilen) veya Manuel
- DeepSeek API anahtarı ([platform.deepseek.com](https://platform.deepseek.com)'dan alın)
- Mevcut kurulum varsa: Geçersiz kıl / Koru / Manuel talimatlar göster

### Manuel Kurulum

Detaylı manuel kurulum talimatları için [MANUAL_INSTALL.md](MANUAL_INSTALL.md) dosyasına bakın.

---

## 🎯 Kurulum Sonrası İlk Kullanım

Kurulum tamamlandıktan sonra DeepSeek V4'ü Claude Code ile kullanmaya başlayabilirsiniz.

### 1️⃣ Tek Kullanımlık Komut

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Bana auth, JWT ve testler içeren bir REST API yap"
```

### 2️⃣ Doğrulama Testi

İlk kullanımdan önce kurulumun doğru çalıştığını doğrulayın:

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

## 📚 Günlük Kullanım Seçenekleri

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

**Linux/macOS (.zshrc veya .bashrc):**
```bash
alias claude-cheap='claude --bare --settings ~/.config/mg-deepseek/claude-deepseek-settings.json --model sonnet'
```

**Windows PowerShell ($PROFILE):**
```powershell
function claude-cheap {
    claude --bare --settings "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json" --model sonnet $args
}
```

**Kullanım:**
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

---

## 🔧 Pratik Kullanım Örnekleri

### Kod Yazma
```bash
claude-cheap "React ile bir todo list bileşeni yap"
```

### Kod İnceleme
```bash
claude-cheap "Bu dosyayı incele ve hataları düzelt"
```

### Test Yazma
```bash
claude-cheap "API için unit testler yaz"
```

### Refactoring
```bash
claude-cheap "Bu kodu temizle ve optimize et"
```

---

## ⚙️ Ayar Dosyası Konumları

| Platform | Konum |
|----------|-------|
| Linux/macOS | `~/.config/mg-deepseek/claude-deepseek-settings.json` |
| Windows | `C:\Users\<KullanıcıAdı>\.config\mg-deepseek\claude-deepseek-settings.json` |

**API Anahtarı Dosyası:**
| Platform | Konum |
|----------|-------|
| Linux/macOS | `~/.config/mg-deepseek/key.env` |
| Windows | `C:\Users\<KullanıcıAdı>\.config\mg-deepseek\key.env` |

---

## 🔄 API Anahtarını Değiştirme veya Yeniden Kurulum

### Yöntem 1: Installer'ı Tekrar Çalıştırın

#### Linux/macOS
```bash
./installer/setup.sh
```

#### Windows
```powershell
python installer\setup.py
```

**Mevcut kurulum varsa şu seçenekler sunulur:**
1. **Mevcut kurulumu geçersiz kıl** — Eski dosyalar yedeklenir, yeni API anahtarı ile yeniden oluşturulur
2. **Mevcut kurulumu koru ve çık** — Hiçbir değişiklik yapılmaz
3. **Manuel moduna geç** — Manuel kurulum talimatları gösterilir

**Yedekleme:** Eski dosyalar `.backup` uzantısı ile korunur:
- `key.env` → `key.env.backup`
- `claude-deepseek-settings.json` → `claude-deepseek-settings.json.backup`

### Yöntem 2: Manuel Değişiklik

1. `~/.config/mg-deepseek/key.env` dosyasını açın
2. Yeni API anahtarını girin:
   ```bash
   export DEEPSEEK_API_KEY="sk-yeni-anahtar"
   ```
3. Dosyayı kaydedin

---

## 🐛 Sorun Giderme

### "Auth conflict" Uyarısı
**Sorun:** Claude Code hem ortam tokeni hem de OAuth girişi görüyor.

**Çözüm:** `--bare` bayrağı kullanın (zorunlu)

### Hala Anthropic Yanıtları Alıyorum
**Sorun:** Varsayılan arka uç hala kullanılıyor.

**Çözüm:** Doğrulama testini çalıştırın:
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
| `projects/.../publishers/anthropic` | Vertex ❌ |
| `bedrock-runtime` | AWS Bedrock ❌ |
| `/anthropic/v1/messages` | DeepSeek ✅ |

### Model Adı Hatası
**Sorun:** `deepseek-v4-pro` gibi doğrudan model adları reddediliyor.

**Çözüm:** Her zaman `sonnet` veya `opus` kullanın. DeepSeek bunları otomatik olarak kendi modellerine eşler.

---

## 💰 Maliyet Karşılaştırması

| Model | Tahmini Maliyet | Kullanım Alanı |
|-------|----------------|----------------|
| Claude Opus | Yüksek | Karmaşık problemler |
| Claude Sonnet | Orta | Genel kodlama |
| **DeepSeek V4 Flash** | **Düşük (~1¢)** | **Günlük kodlama** |
| DeepSeek V4 Pro | Düşük | Düşünme süreci gerektiren görevler |

**Tavsiye:** Günlük kodlama için DeepSeek V4 Flash kullanın, kritik karmaşık görevler için varsayılan arka ucunuzu kullanın.

---

## 📌 Özet

### Kurulum
```bash
# Linux/macOS
chmod +x installer/setup.sh && ./installer/setup.sh

# Windows
installer\install.bat
```

### Kurulum Kontrolü
```bash
ls ~/.config/mg-deepseek/
```

### İlk Test
```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Merhaba dünya"
```

### Günlük Kullanım
```bash
# Alias ile (önerilen)
claude-cheap "Yapılacak iş"

# Veya manuel olarak
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Yapılacak iş"
```

### Yeniden Kurulum / API Anahtarı Değiştirme
```bash
# Installer'ı tekrar çalıştırın
./installer/setup.sh  # veya installer\install.bat (Windows)

# Mevcut kurulumu geçersiz kıl seçeneğini seçin
# Eski dosyalar otomatik yedeklenir
```

---

<div align="center">

**DeepSeek V4 ile verimli kodlama! 🚀**

[@Liarhack](https://tahribat.com/@Liarhack) tarafından Tahribat.com üyeleri için yapılmıştır

</div>