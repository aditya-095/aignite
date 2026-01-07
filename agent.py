import re
from rag_pipeline import retrieve_event_info

def get_response(query: str, chat_history=None):
    context = retrieve_event_info(query)

    if "no documents" in context.lower():
        return "No event documents found. Admin must upload and process files first."

    # Normalize & clean lines
    lines = [
        line.strip()
        for line in context.split("\n")
        if len(line.strip()) > 8
    ]

    q = query.lower()

    # 1️⃣ EVENT DATE
    if "date" in q or "when" in q:
        for line in lines:
            if "event date" in line.lower():
                return f"📅 **EVENT DATE:** {line.split(':',1)[1].strip()}"

    # 2️⃣ EVENT NAME
    if "event name" in q or ("event" in q and "name" in q):
        for line in lines:
            if "event name" in line.lower():
                return f"🏷️ **EVENT NAME:** {line.split(':',1)[1].strip()}"

    # 3️⃣ VENUE / LOCATION
    if any(word in q for word in ["venue", "where", "location", "address"]):
        venue = address = None
        for line in lines:
            if line.lower().startswith("venue:"):
                venue = line.split(":",1)[1].strip()
            if line.lower().startswith("address:"):
                address = line.split(":",1)[1].strip()

        response = ""
        if venue:
            response += f"📍 **VENUE:** {venue}\n"
        if address:
            response += f"🏢 **ADDRESS:** {address}"
        return response.strip()

    # 4️⃣ SCHEDULE / TIMINGS
    if any(word in q for word in ["schedule", "time", "timing", "program"]):
        schedule_lines = []
        capture = False
        for line in lines:
            if line.lower().startswith("schedule"):
                capture = True
                continue
            if capture:
                if ":" in line and re.search(r"\d", line):
                    schedule_lines.append(line)
                else:
                    break

        if schedule_lines:
            return "⏰ **EVENT SCHEDULE:**\n" + "\n".join(schedule_lines)

    # 5️⃣ ORGANIZER ROLES
    if any(word in q for word in ["role", "organizer", "team"]):
        roles = []
        capture = False
        for line in lines:
            if line.lower().startswith("organizer roles"):
                capture = True
                continue
            if capture:
                if ":" in line:
                    roles.append(line)
                else:
                    break

        if roles:
            return "👥 **ORGANIZING TEAM:**\n" + "\n".join(roles)

    # 6️⃣ PARTICIPANT INFO
    if "participant" in q or "bring" in q or "wifi" in q:
        info = []
        capture = False
        for line in lines:
            if line.lower().startswith("participant info"):
                capture = True
                continue
            if capture:
                info.append(line)

        if info:
            return "🎒 **PARTICIPANT INFORMATION:**\n" + "\n".join(info)

    # 7️⃣ FALLBACK
    for line in lines:
        if any(word in line.lower() for word in q.split()):
            return f"ℹ️ **INFO:** {line}"

    return "Try asking: event name, date, venue, schedule, roles, participant info."
