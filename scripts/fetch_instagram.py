#!/usr/bin/env python3
"""Instagramの最新投稿を取得して instagram/posts.json と画像を書き出す。

GitHub Actions（.github/workflows/instagram.yml）から定期的に実行する想定。
使うのは Meta 公式の「Instagram API with Instagram Login」（ホスト: graph.instagram.com）。

環境変数:
  IG_TOKEN        長期アクセストークン（60日有効）。必須。
  IG_LIMIT        表示する件数（既定 9）
  NEW_TOKEN_FILE  トークンを更新したとき、新しいトークンを書き出すファイル名（任意）

画像は Instagram のURLをそのまま使わず、サイト内（instagram/img/）に保存する。
（推定: Instagram の画像URLは時間がたつと開けなくなることがあるため）
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

API = os.environ.get("IG_API_BASE", "https://graph.instagram.com")  # テスト時のみ差し替え
ROOT = Path(__file__).resolve().parent.parent  # site/ の直下
OUT_DIR = ROOT / "instagram"
IMG_DIR = OUT_DIR / "img"


def get_json(url, params):
    q = urllib.parse.urlencode(params)
    with urllib.request.urlopen(f"{url}?{q}", timeout=30) as r:
        return json.load(r)


def download(url, dest):
    with urllib.request.urlopen(url, timeout=60) as r:
        dest.write_bytes(r.read())


def refresh_token(token):
    """長期トークンを更新（作成から24時間以上・期限切れ前なら可能。更新後60日有効）。"""
    try:
        data = get_json(f"{API}/refresh_access_token",
                        {"grant_type": "ig_refresh_token", "access_token": token})
        return data.get("access_token")
    except Exception as e:  # 更新に失敗しても投稿の取得は続ける
        print(f"トークンの更新に失敗しました: {e}", file=sys.stderr)
        return None


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        sys.exit("IG_TOKEN が設定されていません。")
    limit = int(os.environ.get("IG_LIMIT", "9"))

    new_token = refresh_token(token)
    if new_token:
        token = new_token
        out = os.environ.get("NEW_TOKEN_FILE")
        if out:
            Path(out).write_text(new_token)

    fields = "id,media_type,media_url,thumbnail_url,permalink,timestamp,caption"
    data = get_json(f"{API}/me/media", {"fields": fields, "limit": limit, "access_token": token})

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    posts, keep = [], set()
    for m in data.get("data", [])[:limit]:
        # 動画は thumbnail_url、画像・カルーセルは media_url。どちらも無ければ画像なしでリンクだけ載せる。
        src = m.get("thumbnail_url") if m.get("media_type") == "VIDEO" else m.get("media_url")
        src = src or m.get("media_url") or m.get("thumbnail_url")
        img = None
        if src:
            name = f"{m['id']}.jpg"
            dest = IMG_DIR / name
            if not dest.exists():
                try:
                    download(src, dest)
                except Exception as e:
                    print(f"画像の保存に失敗: {m['id']}: {e}", file=sys.stderr)
            if dest.exists():
                img = f"instagram/img/{name}"
                keep.add(name)
        caption = (m.get("caption") or "").strip()
        posts.append({
            "id": m["id"],
            "type": m.get("media_type"),
            "image": img,
            "permalink": m.get("permalink") or "https://www.instagram.com/hiroshi.mobility",
            "timestamp": m.get("timestamp"),
            "alt": caption.splitlines()[0][:80] if caption else "Instagramの投稿",
        })

    # 表示しなくなった古い画像は削除
    for f in IMG_DIR.glob("*.jpg"):
        if f.name not in keep:
            f.unlink()

    (OUT_DIR / "posts.json").write_text(json.dumps({"posts": posts}, ensure_ascii=False, indent=1))
    print(f"{len(posts)}件の投稿を書き出しました。")


if __name__ == "__main__":
    main()
