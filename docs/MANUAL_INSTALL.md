# Manuel Kurulum

Otomatik kurulum aracını kullanmak istemiyorsanız, tüm adımları elle yapabilirsiniz.

---

## 1. DeepSeek API Anahtarı Alın

1. [https://platform.deepseek.com](https://platform.deepseek.com) adresine gidin
2. Kaydolun
3. Bir API anahtarı oluşturun, değeri kopyalayın (`sk-` ile başlar)

---

## 2. Yapılandırma Dizini Oluşturun

### Linux / macOS

```bash
mkdir -p ~/.config/mg-deepseek
chmod 700 ~/.config/mg-deepseek
```

### Windows (PowerShell)

```powershell
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.config\mg-deepseek"
```

---

## 3. API Anahtarını Kaydedin

### Linux / macOS

```bash
echo 'export DEEPSEEK_API_KEY="sk-anahtar-buraya"' > ~/.config/mg-deepseek/key.env
chmod 600 ~/.config/mg-deepseek/key.env
source ~/.config/mg-deepseek/key.env
```

### Windows (PowerShell)

```powershell
Set-Content -Path "$env:USERPROFILE\.config\mg-deepseek\key.env" `
  -Value 'export DEEPSEEK_API_KEY="sk-anahtar-buraya"'
```

---

## 4. Ayar Dosyasını Oluşturun

### Linux / macOS

```bash
cat > ~/.config/mg-deepseek/claude-deepseek-settings.json << 'EOF'
{
  "env": {
    "CLAUDE_CODE_USE_VERTEX": "",
    "ANTHROPIC_VERTEX_PROJECT_ID": "",
    "CLOUD_ML_REGION": "",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "$DEEPSEEK_API_KEY",
    "ANTHROPIC_API_KEY": "$DEEPSEEK_API_KEY"
  }
}
EOF
chmod 600 ~/.config/mg-deepseek/claude-deepseek-settings.json
```

### Windows (PowerShell)

```powershell
@'
{
  "env": {
    "CLAUDE_CODE_USE_VERTEX": "",
    "ANTHROPIC_VERTEX_PROJECT_ID": "",
    "CLOUD_ML_REGION": "",
    "ANTHROPIC_DEFAULT_OPUS_MODEL": "",
    "ANTHROPIC_BASE_URL": "https://api.deepseek.com/anthropic",
    "ANTHROPIC_AUTH_TOKEN": "$DEEPSEEK_API_KEY",
    "ANTHROPIC_API_KEY": "$DEEPSEEK_API_KEY"
  }
}
'@ | Set-Content -Path "$env:USERPROFILE\.config\mg-deepseek\claude-deepseek-settings.json"
```

> **Neden boş dizgiler?** İlk 4 anahtardaki boş dizgiler Vertex / Bedrock / OAuth tabanlı varsayılanları etkisiz hale getirir. Alttaki 3 anahtar Claude Code'u DeepSeek'in Anthropic uyumlu uç noktasına yönlendirir.

---

## 5. Doğrulayın

```bash
claude --bare \
  --settings ~/.config/mg-deepseek/claude-deepseek-settings.json \
  --model sonnet \
  "Şunu cevapla: SWAP_TEST"
```

Yanıt alırsanız kurulum başarılıdır. Kullanım detayları için [USAGE.md](USAGE.md) dosyasına bakın.