import asyncio
import argparse
import logging
import os
import re
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.errors import FloodWaitError
from telethon.tl.functions.messages import GetRepliesRequest
from telethon.tl.types import Message
import anthropic

load_dotenv(Path(__file__).parent / ".env")

API_ID     = int(os.environ["TG_API_ID"])
API_HASH   = os.environ["TG_API_HASH"]
PHONE      = os.environ["TG_PHONE"]
ANTH_KEY   = os.environ["ANTHROPIC_API_KEY"]

DEFAULT_GROUP = "Anatomie-Prüfer #AKsammlung"
MODEL         = "claude-opus-4-6"
MAX_CHARS  = 500_000

EXTRACTION_PROMPT = (
    "Du bist ein medizinischer Lernassistent. Aus dem folgenden Telegram-Chat-Verlauf "
    "einer Prüfungsvorbereitungsgruppe für Humanmedizin (Anatomie, 3. Prüfung: Kopf, "
    "Bauch & Becken an der LMU) sollst du alle Prüfungsfragen extrahieren, die Studenten "
    "nach ihrer mündlichen Prüfung eingetragen haben. Gib NUR die Fragen aus, nummeriert, "
    "ohne Antworten, ohne Kommentare, ohne Kontext-Nachrichten. Falls eine Antwort/"
    "Erklärung direkt bei der Frage steht, füge sie als eingerückten Hinweis darunter ein."
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.FileHandler("run.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
log = logging.getLogger(__name__)

# Rate-limit state (aus API-Response-Headern)
_tokens_remaining: int | None = None
_tokens_reset_at: float | None = None


def update_rate_limit(headers: dict):
    global _tokens_remaining, _tokens_reset_at
    if r := headers.get("x-ratelimit-remaining-tokens"):
        _tokens_remaining = int(r)
    if r := headers.get("x-ratelimit-reset-tokens"):
        total = sum(
            int(v) * {"s": 1, "m": 60, "h": 3600}[u]
            for v, u in re.findall(r"(\d+)([smh])", r)
        )
        _tokens_reset_at = time.time() + total


async def wait_for_tokens():
    global _tokens_remaining
    if _tokens_remaining is not None and _tokens_remaining < 1000:
        wait = max(0.0, (_tokens_reset_at or time.time() + 60) - time.time()) + 3
        log.info(f"Token-Limit niedrig ({_tokens_remaining}) – warte {wait:.0f}s …")
        await asyncio.sleep(wait)
        _tokens_remaining = None


async def get_all_replies(client: TelegramClient, peer, msg_id: int) -> list[Message]:
    replies = []
    offset_id = 0
    while True:
        try:
            result = await client(GetRepliesRequest(
                peer=peer, msg_id=msg_id,
                offset_id=offset_id, offset_date=None,
                add_offset=0, limit=100, max_id=0, min_id=0, hash=0,
            ))
            batch = result.messages
            if not batch:
                break
            replies.extend(batch)
            if len(batch) < 100:
                break
            offset_id = batch[-1].id
            await asyncio.sleep(1.0)
        except FloodWaitError as e:
            log.warning(f"FloodWait: {e.seconds}s …")
            await asyncio.sleep(e.seconds + 3)
        except Exception as e:
            log.error(f"Replies für msg_id={msg_id} abgebrochen: {e}")
            break
    return replies


def may_messages(messages: list[Message], year: int) -> list[Message]:
    return [m for m in messages if m.date and m.date.year == year and m.date.month == 5]


def to_text(messages: list[Message]) -> str:
    return "\n".join(
        f"[{m.date:%Y-%m-%d %H:%M}] {m.message}"
        for m in messages
        if m.message and m.message.strip()
    )


def safe_filename(name: str) -> str:
    return re.sub(r"\s+", "_", re.sub(r"[^\w\s\-äöüÄÖÜß]", "", name).strip())[:120] or "Unbekannt"


def prufer_name(msg: Message) -> str:
    first_line = (msg.message or "").strip().split("\n")[0]
    return re.sub(r"[^\w\s\-äöüÄÖÜß.,()]", "", first_line).strip() or f"Post_{msg.id}"


async def call_claude(client: anthropic.AsyncAnthropic, prompt: str) -> str:
    for attempt in range(2):
        try:
            await wait_for_tokens()
            resp = await client.messages.with_raw_response.create(
                model=MODEL,
                max_tokens=4096,
                messages=[{"role": "user", "content": prompt}],
            )
            update_rate_limit(dict(resp.headers))
            msg = resp.parse()
            log.info(f"  Tokens: {msg.usage.input_tokens} in / {msg.usage.output_tokens} out")
            return msg.content[0].text
        except anthropic.RateLimitError:
            if attempt == 0:
                log.warning("RateLimitError – warte 65s …")
                await asyncio.sleep(65)
            else:
                raise


async def extract_questions(
    client: anthropic.AsyncAnthropic, raw_text: str, prufer: str, year: int
) -> str | None:
    if not raw_text.strip():
        return None
    chunks = [raw_text[i:i + MAX_CHARS] for i in range(0, len(raw_text), MAX_CHARS)]
    parts = []
    for i, chunk in enumerate(chunks, 1):
        prompt = (
            f"{EXTRACTION_PROMPT}\n\n"
            f"--- CHAT-VERLAUF {prufer} (Teil {i}/{len(chunks)}, Mai {year}) ---\n{chunk}"
        )
        parts.append(await call_claude(client, prompt))
    return "\n\n".join(parts)


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--year-from", type=int, default=2021)
    parser.add_argument("--year-to", type=int, default=datetime.now().year)
    parser.add_argument("--group", type=str, default=None)
    parser.add_argument("--channel", type=str, default=DEFAULT_GROUP,
                        help="Name der Telegram-Gruppe (Teilstring reicht)")
    args = parser.parse_args()
    years = range(args.year_from, args.year_to + 1)

    output_dir = Path(f"output_{args.channel[:30].replace(' ', '_')}")
    output_dir.mkdir(exist_ok=True)
    log.info(f"=== Kanal: {args.channel} | Jahre {args.year_from}–{args.year_to} | Filter: {args.group or 'alle'} ===")

    claude = anthropic.AsyncAnthropic(api_key=ANTH_KEY)

    session_path = str(Path(__file__).parent / "session")
    async with TelegramClient(session_path, API_ID, API_HASH) as tg:
        await tg.start(phone=PHONE)

        target = None
        async for dialog in tg.iter_dialogs():
            if args.channel.lower() in dialog.name.lower():
                target = dialog.entity
                log.info(f"Gruppe: {dialog.name}")
                break

        if target is None:
            log.error(f"'{args.channel}' nicht gefunden.")
            return

        posts = [
            msg async for msg in tg.iter_messages(target, limit=None)
            if isinstance(msg, Message) and not msg.reply_to and (msg.message or "").strip()
        ]
        log.info(f"{len(posts)} Posts gefunden.")

        results: dict[str, dict[int, str]] = {}
        failed = []

        for post in posts:
            name = prufer_name(post)
            if args.group and args.group.lower() not in name.lower():
                continue

            log.info(f"── {name} ──")
            try:
                replies = await get_all_replies(tg, target, post.id)
                log.info(f"  {len(replies)} Replies total")

                year_qs: dict[int, str] = {}
                for year in years:
                    msgs = may_messages(replies, year)
                    if not msgs:
                        continue
                    log.info(f"  Mai {year}: {len(msgs)} Nachrichten")
                    qs = await extract_questions(claude, to_text(msgs), name, year)
                    if qs:
                        year_qs[year] = qs

                if not year_qs:
                    await asyncio.sleep(1.0)
                    continue

                out = output_dir / f"{safe_filename(name)}.md"
                lines = [f"# {name}", ""]
                for year, qs in sorted(year_qs.items()):
                    lines += [f"## Mai {year}", "", qs, ""]
                out.write_text("\n".join(lines), encoding="utf-8")
                log.info(f"  → {out}")
                results[name] = year_qs

            except Exception as e:
                log.error(f"FEHLER {name}: {e}", exc_info=True)
                failed.append(name)

            await asyncio.sleep(2.0)

        if results:
            lines = [
                "# Anatomie Altklausurfragen – LMU Humanmedizin",
                "## Themenbereich: Kopf, Bauch & Becken (3. Prüfung)",
                f"*Gesammelt aus Telegram-Prüfungsgruppen, Mai {args.year_from}–{args.year_to}*",
                "", "---", "",
            ]
            for name, year_qs in results.items():
                lines += [f"## {name}", ""]
                for year, qs in sorted(year_qs.items()):
                    lines += [f"### Mai {year}", "", qs, ""]
                lines += ["---", ""]
            (output_dir / "ALLE_FRAGEN.md").write_text("\n".join(lines), encoding="utf-8")
            log.info(f"ALLE_FRAGEN.md: {len(results)} Prüfer")

        log.info(f"=== Fertig: {len(results)} Prüfer ===")
        if failed:
            log.warning(f"Fehlgeschlagen: {', '.join(failed)}")


if __name__ == "__main__":
    asyncio.run(main())
