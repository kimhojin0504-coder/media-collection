"""A tiny JSON-backed store for favorites and ratings."""

import json
from datetime import datetime
from pathlib import Path


class Library:
    def __init__(self, file_path="library.json"):
        self.file_path = Path(file_path)

    def _read(self):
        if not self.file_path.exists():
            return {}
        try:
            return json.loads(self.file_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}

    def _write(self, data):
        self.file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def get_user_data(self, username):
        data = self._read()
        return data.get(username, {"favorites": [], "ratings": {}, "comments": []})

    @staticmethod
    def _media_key(media):
        return media.__class__.__name__.lower(), str(media.media_id)

    def add_comment(self, username, media, text):
        data = self._read()
        user_data = data.setdefault(username, {"favorites": [], "ratings": {}, "comments": []})
        comments = user_data.setdefault("comments", [])
        comments.append({
            "media_type": media.__class__.__name__.lower(),
            "media_id": str(media.media_id),
            "title": media.title,
            "text": text.strip(),
            "created_at": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
        })
        self._write(data)

    def get_comments(self, media):
        media_type, media_id = self._media_key(media)
        comments = []
        for username, user_data in self._read().items():
            if not isinstance(user_data, dict):
                continue
            for comment in user_data.get("comments", []):
                if comment.get("media_type") == media_type and str(comment.get("media_id")) == media_id:
                    comments.append({**comment, "username": username})
        return sorted(comments, key=lambda comment: comment.get("created_at", ""), reverse=True)

    def add_favorite(self, username, media):
        data = self._read()
        user_data = data.setdefault(username, {"favorites": [], "ratings": {}})
        media_data = media.to_dict()
        existing = {
            (item.get("media_type"), str(item.get("media_id")))
            for item in user_data["favorites"]
        }
        media_key = (media_data["media_type"], str(media_data["media_id"]))
        if media_key not in existing:
            user_data["favorites"].append(media_data)
        self._write(data)

    def set_rating(self, username, media, rating):
        data = self._read()
        user_data = data.setdefault(username, {"favorites": [], "ratings": {}})
        rating_data = media.to_dict()
        rating_data["rating"] = int(rating)
        user_data["ratings"][f"{media.__class__.__name__.lower()}:{media.media_id}"] = rating_data
        self._write(data)

    @staticmethod
    def _media_type(item, rating_key=""):
        return item.get("media_type") or rating_key.split(":", 1)[0]

    @staticmethod
    def _genres(item):
        genres = item.get("genres", [])
        if isinstance(genres, str):
            genres = [genres]
        return {str(genre).strip().lower() for genre in genres if str(genre).strip()}

    def get_recommendations(self, username, media_type, candidates, limit=20):
        """Recommend same-type titles that match genres from highly rated items."""
        data = self._read()
        user_data = data.get(username, {"favorites": [], "ratings": {}})
        ratings = user_data.get("ratings", {})
        favorites = user_data.get("favorites", [])

        seen = set()
        favorite_ids = set()
        preferred_genres = set()
        for rating_key, item in ratings.items():
            item_type = self._media_type(item, rating_key)
            item_id = str(item.get("media_id", rating_key.split(":", 1)[-1]))
            seen.add((item_type, item_id))
            if item_type == media_type and int(item.get("rating", 0)) >= 4:
                preferred_genres.update(self._genres(item))
        for item in favorites:
            item_type = self._media_type(item)
            item_id = str(item.get("media_id", ""))
            favorite_ids.add((item_type, item_id))
            if item_type == media_type:
                preferred_genres.update(self._genres(item))

        if not preferred_genres:
            return []

        ranked = []
        for media in candidates:
            item = media.to_dict()
            item_type = item["media_type"]
            item_id = str(item.get("media_id", ""))
            if item_type != media_type or (item_type, item_id) in seen or (item_type, item_id) in favorite_ids:
                continue
            matched_genres = self._genres(item) & preferred_genres
            if matched_genres:
                rating = float(item.get("site_rating") or 0)
                ranked.append((len(matched_genres), rating, media))

        ranked.sort(key=lambda result: (result[0], result[1]), reverse=True)
        return [result[2] for result in ranked[:limit]]

    def get_similar_member_items(self, username, media_type, limit=20):
        """Find highly rated titles from members with overlapping ratings."""
        data = self._read()
        current = data.get(username, {"ratings": {}, "favorites": []})
        current_ratings = current.get("ratings", {})
        current_ids = set(current_ratings)
        for item in current.get("favorites", []):
            current_ids.add(f"{item.get('media_type', '')}:{item.get('media_id', '')}")

        similar_members = []
        for other_name, other_data in data.items():
            if other_name == username:
                continue
            other_ratings = other_data.get("ratings", {})
            common_keys = current_ratings.keys() & other_ratings.keys()
            if not common_keys:
                continue
            closeness = sum(
                5 - abs(int(current_ratings[key].get("rating", 0)) - int(other_ratings[key].get("rating", 0)))
                for key in common_keys
            ) / len(common_keys)
            similar_members.append((len(common_keys), closeness, other_ratings))

        similar_members.sort(key=lambda result: (result[0], result[1]), reverse=True)
        recommendations = {}
        for shared_count, closeness, ratings in similar_members:
            for rating_key, item in ratings.items():
                item_type = self._media_type(item, rating_key)
                if item_type != media_type or int(item.get("rating", 0)) < 4 or rating_key in current_ids:
                    continue
                item_id = str(item.get("media_id", rating_key.split(":", 1)[-1]))
                record = dict(item)
                record.setdefault("media_type", item_type)
                record.setdefault("media_id", item_id)
                record["similarity"] = (shared_count, closeness)
                recommendations[rating_key] = record

        results = sorted(
            recommendations.values(),
            key=lambda item: (item["similarity"][0], item["similarity"][1], item.get("rating", 0)),
            reverse=True,
        )
        return results[:limit]
