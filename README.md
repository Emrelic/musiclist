# YouTube Playlist Creator

Bir şarkıcının belli görüntülenme sayısının üzerindeki şarkılarını bulup playlist oluşturan CLI aracı.

## Özellikler

- Şarkıcı adına göre YouTube'da arama
- Minimum görüntülenme sayısına göre filtreleme
- Farklı çıktı formatları (txt, m3u, json)
- Kanal bazlı arama desteği

## Kurulum

```bash
git clone https://github.com/YOUR_USERNAME/youtube-playlist-creator.git
cd youtube-playlist-creator
```

### YouTube API Key Alma

1. [Google Cloud Console](https://console.cloud.google.com) adresine gidin
2. Yeni bir proje oluşturun
3. **APIs & Services > Library** bölümünden **YouTube Data API v3**'ü etkinleştirin
4. **APIs & Services > Credentials** bölümünden **Create Credentials > API Key** seçin
5. Oluşan key'i kopyalayın

## Kullanım

```bash
# API key'i environment variable olarak ayarla
export YOUTUBE_API_KEY=your_api_key_here

# Temel kullanım
python youtube_playlist_creator.py "Tarkan" --min-views 1M

# 10 milyon üzeri görüntülenmeli şarkılar
python youtube_playlist_creator.py "Sezen Aksu" --min-views 10M

# m3u formatında kaydet
python youtube_playlist_creator.py "Duman" --min-views 500K --format m3u

# JSON formatında kaydet
python youtube_playlist_creator.py "Mor ve Ötesi" --min-views 2M --format json

# Şarkıcının kanalından ara
python youtube_playlist_creator.py "Tarkan" --min-views 5M --use-channel
```

## Parametreler

| Parametre | Kısa | Açıklama | Varsayılan |
|-----------|------|----------|------------|
| `artist` | - | Şarkıcı/sanatçı adı (zorunlu) | - |
| `--min-views` | `-m` | Minimum görüntülenme sayısı | 1M |
| `--output` | `-o` | Çıktı dosya adı | {artist}_playlist.txt |
| `--format` | `-f` | Çıktı formatı (txt/m3u/json) | txt |
| `--max-results` | `-n` | Maksimum arama sonucu | 50 |
| `--use-channel` | - | Kanal bazlı arama | false |

## Görüntülenme Formatları

- `1M` = 1.000.000
- `500K` = 500.000
- `1B` = 1.000.000.000
- Veya direkt sayı: `1000000`

## Çıktı Formatları

### txt
```
# YouTube Playlist
# Şarkıcı bazlı otomatik oluşturuldu

# Şarkı Adı - 10.5M görüntülenme
https://www.youtube.com/watch?v=VIDEO_ID
```

### m3u
```
#EXTM3U
#EXTINF:-1,Şarkı Adı
https://www.youtube.com/watch?v=VIDEO_ID
```

### json
```json
[
  {
    "id": "VIDEO_ID",
    "title": "Şarkı Adı",
    "channel": "Kanal Adı",
    "views": 10500000,
    "url": "https://www.youtube.com/watch?v=VIDEO_ID"
  }
]
```

## Lisans

MIT
