<div align="center">

# Claude Code × DeepSeek V4

**Claude Code'un API çağrılarını DeepSeek V4 üzerinden yönlendirin**

Aynı Claude Code arayüzü · Aynı beceriler · Aynı iş akışı · Daha düşük maliyet

[🚀 Hızlı Kurulum](#-hızlı-kurulum) · [📖 Kullanım](docs/USAGE.md) · [🐛 Sorun Giderme](#-sorun-giderme) · [📚 Kaynaklar](#-kaynaklar)

</div>

---

## ✨ Ne yapar?

Bu proje, Claude Code'un `claude` komutunu Anthropic yerine **DeepSeek V4** backend'ine yönlendirir. Tek bir `--settings` dosyası ile çalışır; mevcut Claude Code kurulumunuzu bozmaz.

- ✅ Mevcut arka ucunuzla **yan yana** çalışır (çakışma yok)
- ✅ Aynı Claude Code UI, beceriler ve iş akışı
- ✅ Güvenli kurulum (API anahtarı gizli saklanır, dosya izinleri ayarlı)
- ✅ Windows, Linux ve macOS desteği

## 🚀 Hızlı Kurulum

### Otomatik Kurulum (Önerilen)

**Linux / macOS:**
```bash
chmod +x installer/setup.sh
./installer/setup.sh
```

**Windows:**
```powershell
# Çift tıklayarak veya komut satırından:
installer\install.bat

# Alternatif:
python installer\setup.py
```

Kurulum sırasında sizden DeepSeek API anahtarı istenir. Önce [platform.deepseek.com](https://platform.deepseek.com) adresinden kaydolup bir anahtar alın (`sk-` ile başlar).

### Manuel Kurulum

Tüm adımları kendiniz yapmak isterseniz → **[docs/MANUAL_INSTALL.md](docs/MANUAL_INSTALL.md)**

## 📖 Kullanım

Kurulumdan sonra DeepSeek ile çalıştırmak için:

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Bana auth, JWT ve testler içeren bir REST API yap"
```

> **Önemli:** `--bare` bayrağı gereklidir. Model adı `sonnet` veya `opus` olmalı (otomatik olarak DeepSeek V4 Flash'a eşlenir).

Daha pratik kullanım için alias/takma ad kurulumu dahil tüm detaylar → **[docs/USAGE.md](docs/USAGE.md)**

## 📁 Proje Yapısı

```
Claude-DeepSeekV4/
├── README.md                      # Bu dosya
├── docs/
│   ├── USAGE.md                   # Detaylı kullanım kılavuzu
│   └── MANUAL_INSTALL.md          # Manuel kurulum talimatları
├── installer/
│   ├── setup.py                   # Çapraz platform kurulum aracı (Python)
│   ├── setup.sh                   # Linux/macOS kurulum aracı (Bash)
│   └── install.bat                # Windows başlatıcı (Python bulur ve çalıştırır)
├── examples/
│   ├── key.env.example            # Örnek API anahtarı dosyası
│   └── claude-deepseek-settings.json.example  # Örnek ayar dosyası
├── .github/
│   └── ISSUE_TEMPLATE/            # GitHub issue şablonları
├── .gitignore
├── LICENSE
└── Makefile                       # Kısayol komutları (make install)
```

## 🔧 Nasıl Çalışır?

Claude Code iki yapılandırma anahtarını kabul eder:

- `ANTHROPIC_BASE_URL` — API isteğinin nereye gönderileceği
- `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_API_KEY` — Kimlik doğrulama

DeepSeek, `https://api.deepseek.com/anthropic` adresinde Anthropic uyumlu bir uç nokta sunar. Bu anahtarları `--settings` ile sağlayarak, global yapılandırmaya dokunmadan tek bir `claude` çağrısını DeepSeek'e yönlendirebilirsiniz. `--bare` bayrağı, OAuth anahtar zinciri ve otomatik algılanan sağlayıcıların (Vertex AI, AWS Bedrock) önceliğini almasını engeller.

## 🐛 Sorun Giderme

<details>
<summary><b>Hala Anthropic yanıtları alıyorum</b></summary>

Doğrulama testini çalıştırın:

```bash
claude --bare --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --debug-file /tmp/check.log --model sonnet "test"
grep "API REQUEST" /tmp/check.log
```

| URL İçeriği | Anlamı |
|-------------|--------|
| `projects/.../publishers/anthropic` | Vertex'e bağlısınız |
| `bedrock-runtime` | AWS Bedrock üzerindesiniz |
| `/anthropic/v1/messages` | ✅ DeepSeek (doğru) |

</details>

<details>
<summary><b>Auth conflict uyarısı</b></summary>

Claude Code hem ortam tokeni hem de OAuth girişi görüyor. `--bare` bayrağını kullandığınızdan emin olun.

</details>

<details>
<summary><b>--model deepseek-v4-pro reddediliyor</b></summary>

Claude Code model adlarını Anthropic izin listesine göre doğrular. `sonnet` veya `opus` kullanın; DeepSeek bunu sunucu tarafında kendi modeline eşler.

</details>

Daha fazla çözüm için → **[docs/USAGE.md](docs/USAGE.md#-sorun-giderme)**

## 📚 Kaynaklar

| Kaynak | Link |
|--------|------|
| DeepSeek API Dokümantasyonu | [api-docs.deepseek.com](https://api-docs.deepseek.com) |
| DeepSeek Fiyatlandırma | [api-docs.deepseek.com/models-pricing](https://api-docs.deepseek.com/models-pricing) |
| Claude Code Dokümantasyonu | [docs.anthropic.com/claude/docs/claude-code](https://docs.anthropic.com/claude/docs/claude-code) |

## 📄 Lisans

MIT Lisansı — detaylar için [LICENSE](LICENSE) dosyasına bakın.

---

<div align="center">

**[@Liarhack](https://tahribat.com/@Liarhack)** tarafından **Tahribat.com** üyeleri için yapılmıştır

</div>