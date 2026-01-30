#!/usr/bin/env python3
"""
YouTube Şarkıcı Playlist Oluşturucu
Bir şarkıcının belli görüntülenme sayısının üzerindeki şarkılarını listeler.
"""

import argparse
import json
import os
import sys
from urllib.request import urlopen, Request
from urllib.parse import urlencode, quote_plus
from urllib.error import HTTPError


API_BASE_URL = "https://www.googleapis.com/youtube/v3"


def get_api_key():
    """API key'i environment variable veya kullanıcıdan al."""
    api_key = os.environ.get("YOUTUBE_API_KEY")
    if not api_key:
        api_key = input("YouTube API Key'inizi girin: ").strip()
    return api_key


def api_request(endpoint, params, api_key):
    """YouTube API'ye istek gönder."""
    params["key"] = api_key
    url = f"{API_BASE_URL}/{endpoint}?{urlencode(params)}"

    try:
        req = Request(url, headers={"Accept": "application/json"})
        with urlopen(req) as response:
            return json.loads(response.read().decode())
    except HTTPError as e:
        if e.code == 403:
            print("Hata: API kotası aşıldı veya API key geçersiz.")
        elif e.code == 400:
            print("Hata: Geçersiz istek parametresi.")
        else:
            print(f"HTTP Hatası: {e.code}")
        sys.exit(1)


def search_artist_channel(artist_name, api_key):
    """Şarkıcının YouTube kanalını bul."""
    params = {
        "part": "snippet",
        "q": artist_name,
        "type": "channel",
        "maxResults": 5
    }

    results = api_request("search", params, api_key)

    if not results.get("items"):
        print(f"'{artist_name}' için kanal bulunamadı.")
        return None

    print(f"\nBulunan kanallar:")
    for i, item in enumerate(results["items"], 1):
        title = item["snippet"]["title"]
        desc = item["snippet"]["description"][:60] + "..." if item["snippet"]["description"] else ""
        print(f"  {i}. {title}")
        if desc:
            print(f"     {desc}")

    while True:
        try:
            choice = input("\nKanal numarasını seçin (1-5, iptal için 0): ").strip()
            choice = int(choice)
            if choice == 0:
                return None
            if 1 <= choice <= len(results["items"]):
                return results["items"][choice - 1]["id"]["channelId"]
        except ValueError:
            pass
        print("Geçersiz seçim, tekrar deneyin.")


def search_artist_videos(artist_name, api_key, max_results=50):
    """Şarkıcının şarkılarını ara."""
    params = {
        "part": "snippet",
        "q": f"{artist_name} official music video",
        "type": "video",
        "videoCategoryId": "10",  # Music category
        "maxResults": max_results,
        "order": "viewCount"
    }

    results = api_request("search", params, api_key)
    return results.get("items", [])


def get_video_details(video_ids, api_key):
    """Video detaylarını (görüntülenme sayısı dahil) al."""
    if not video_ids:
        return []

    params = {
        "part": "snippet,statistics",
        "id": ",".join(video_ids)
    }

    results = api_request("videos", params, api_key)
    return results.get("items", [])


def get_channel_videos(channel_id, api_key, max_results=50):
    """Kanalın videolarını al."""
    params = {
        "part": "snippet",
        "channelId": channel_id,
        "type": "video",
        "maxResults": max_results,
        "order": "viewCount"
    }

    results = api_request("search", params, api_key)
    return results.get("items", [])


def format_view_count(count):
    """Görüntülenme sayısını okunabilir formata çevir."""
    count = int(count)
    if count >= 1_000_000_000:
        return f"{count / 1_000_000_000:.1f}B"
    elif count >= 1_000_000:
        return f"{count / 1_000_000:.1f}M"
    elif count >= 1_000:
        return f"{count / 1_000:.1f}K"
    return str(count)


def parse_view_count(view_str):
    """Kullanıcının girdiği görüntülenme limitini parse et (örn: 1M, 500K, 1000000)."""
    view_str = view_str.upper().strip().replace(",", "").replace(".", "")

    multipliers = {
        "K": 1_000,
        "M": 1_000_000,
        "B": 1_000_000_000
    }

    for suffix, multiplier in multipliers.items():
        if view_str.endswith(suffix):
            try:
                return int(float(view_str[:-1]) * multiplier)
            except ValueError:
                pass

    try:
        return int(view_str)
    except ValueError:
        return None


def save_playlist(songs, filename, format_type="txt"):
    """Playlist'i dosyaya kaydet."""
    if format_type == "txt":
        with open(filename, "w", encoding="utf-8") as f:
            f.write("# YouTube Playlist\n")
            f.write("# Şarkıcı bazlı otomatik oluşturuldu\n\n")
            for song in songs:
                f.write(f"# {song['title']} - {format_view_count(song['views'])} görüntülenme\n")
                f.write(f"https://www.youtube.com/watch?v={song['id']}\n\n")

    elif format_type == "m3u":
        with open(filename, "w", encoding="utf-8") as f:
            f.write("#EXTM3U\n")
            for song in songs:
                f.write(f"#EXTINF:-1,{song['title']}\n")
                f.write(f"https://www.youtube.com/watch?v={song['id']}\n")

    elif format_type == "json":
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(songs, f, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(
        description="YouTube'da şarkıcı şarkılarından playlist oluştur",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  python youtube_playlist_creator.py "Tarkan" --min-views 10M
  python youtube_playlist_creator.py "Sezen Aksu" --min-views 5M --output playlist.txt
  python youtube_playlist_creator.py "Duman" --min-views 1M --format m3u
        """
    )

    parser.add_argument("artist", help="Şarkıcı/sanatçı adı")
    parser.add_argument(
        "--min-views", "-m",
        default="1M",
        help="Minimum görüntülenme sayısı (örn: 1M, 500K, 1000000). Varsayılan: 1M"
    )
    parser.add_argument(
        "--output", "-o",
        help="Çıktı dosya adı. Varsayılan: {artist}_playlist.txt"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["txt", "m3u", "json"],
        default="txt",
        help="Çıktı formatı: txt, m3u veya json. Varsayılan: txt"
    )
    parser.add_argument(
        "--max-results", "-n",
        type=int,
        default=50,
        help="Aranacak maksimum video sayısı (API limiti: 50). Varsayılan: 50"
    )
    parser.add_argument(
        "--use-channel",
        action="store_true",
        help="Şarkıcının kanalından videoları al (daha doğru sonuçlar)"
    )

    args = parser.parse_args()

    # Görüntülenme limitini parse et
    min_views = parse_view_count(args.min_views)
    if min_views is None:
        print(f"Hata: Geçersiz görüntülenme sayısı: {args.min_views}")
        print("Örnek formatlar: 1M, 500K, 1000000")
        sys.exit(1)

    # API key al
    api_key = get_api_key()
    if not api_key:
        print("Hata: API key gerekli!")
        sys.exit(1)

    print(f"\n{'='*60}")
    print(f"Şarkıcı: {args.artist}")
    print(f"Minimum Görüntülenme: {format_view_count(min_views)}")
    print(f"{'='*60}\n")

    # Videoları ara
    video_items = []

    if args.use_channel:
        print("Kanal aranıyor...")
        channel_id = search_artist_channel(args.artist, api_key)
        if channel_id:
            print(f"\nKanal videoları alınıyor...")
            video_items = get_channel_videos(channel_id, api_key, args.max_results)

    if not video_items:
        print("Şarkılar aranıyor...")
        video_items = search_artist_videos(args.artist, api_key, args.max_results)

    if not video_items:
        print("Hiç video bulunamadı.")
        sys.exit(0)

    # Video ID'lerini topla
    video_ids = [item["id"]["videoId"] if isinstance(item["id"], dict) else item["id"]
                 for item in video_items]

    # Video detaylarını al
    print("Video detayları alınıyor...")
    video_details = get_video_details(video_ids, api_key)

    # Görüntülenme sayısına göre filtrele
    filtered_songs = []
    for video in video_details:
        view_count = int(video["statistics"].get("viewCount", 0))
        if view_count >= min_views:
            filtered_songs.append({
                "id": video["id"],
                "title": video["snippet"]["title"],
                "channel": video["snippet"]["channelTitle"],
                "views": view_count,
                "url": f"https://www.youtube.com/watch?v={video['id']}"
            })

    # Görüntülenme sayısına göre sırala
    filtered_songs.sort(key=lambda x: x["views"], reverse=True)

    if not filtered_songs:
        print(f"\n{format_view_count(min_views)} görüntülenmenin üzerinde şarkı bulunamadı.")
        sys.exit(0)

    # Sonuçları göster
    print(f"\n{'='*60}")
    print(f"Bulunan Şarkılar ({len(filtered_songs)} adet):")
    print(f"{'='*60}\n")

    for i, song in enumerate(filtered_songs, 1):
        print(f"{i:2}. {song['title'][:50]:<50}")
        print(f"    Görüntülenme: {format_view_count(song['views']):>10}")
        print(f"    URL: {song['url']}")
        print()

    # Dosyaya kaydet
    output_file = args.output or f"{args.artist.replace(' ', '_')}_playlist.{args.format}"
    save_playlist(filtered_songs, output_file, args.format)

    print(f"{'='*60}")
    print(f"Playlist kaydedildi: {output_file}")
    print(f"Toplam {len(filtered_songs)} şarkı")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
