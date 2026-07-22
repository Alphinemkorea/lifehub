from datetime import datetime, time
from app.models import JournalEntry, GratitudeEntry, Memory

class SocialService:
    def __init__(self, user):
        self.user = user

    @property
    def timeline(self):
        items = []

        journals = JournalEntry.query.filter_by(user_id=self.user.id).all()
        for journal in journals:
            items.append({
                "type": "journal",
                "date": journal.created_at,  # This is already a datetime
                "object": journal
            })

        gratitudes = GratitudeEntry.query.filter_by(user_id=self.user.id).all()
        for gratitude in gratitudes:
            items.append({
                "type": "gratitude",
                "date": gratitude.created_at,  # This is already a datetime
                "object": gratitude
            })

        memories = Memory.query.filter_by(user_id=self.user.id).all()
        for memory in memories:
            # CONVERSION: Convert date to datetime to match the others
            dt_date = datetime.combine(memory.memory_date, time.min)
            items.append({
                "type": "memory",
                "date": dt_date,
                "object": memory
            })

        # Sort the normalized list
        items.sort(
            key=lambda x: x["date"],
            reverse=True
        )

        return items