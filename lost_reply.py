"""A runnable local example. The parent owns SQLite. Each worker starts from the same intent."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys


def worker():
    # A restarted worker still has this intent. It has no copy of the receipt.
    print(json.dumps(["job-1", "report-1", "three files"]), flush=True)
    reply = sys.stdin.readline()
    if not reply:
        return 42  # connection closed while waiting for the outcome
    print(reply.strip())
    return 0


def publish(db, request, *, deduplicate=True):
    job, operation, payload = request
    with db:
        db.execute("BEGIN IMMEDIATE")
        allowed, balance = db.execute("SELECT allowed, balance FROM jobs WHERE id=?", (job,)).fetchone()
        if not allowed:
            return "refused"
        if deduplicate:
            prior = db.execute("SELECT id, body FROM reports WHERE job=? AND operation=?",
                               (job, operation)).fetchone()
            if prior:
                return f"receipt-{prior[0]}" if prior[1] == payload else "conflict"
        if balance < 4:
            return "insufficient budget"
        db.execute("UPDATE jobs SET balance=balance-4 WHERE id=?", (job,))
        report = db.execute("INSERT INTO reports(job, operation, body) VALUES(?,?,?)", request)
        return f"receipt-{report.lastrowid}"


def attempt(db, deduplicate, drop):
    with subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--worker"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as child:
        request = json.loads(child.stdout.readline())
        receipt = publish(db, request, deduplicate=deduplicate)
        # publish() has committed. Close the pipe without sending the first reply.
        seen, _ = child.communicate(input="" if drop else receipt + "\n", timeout=10)
        if child.returncode != (42 if drop else 0) or seen.strip() != ("" if drop else receipt):
            raise RuntimeError("unexpected worker outcome")
        return request, receipt


def experiment(deduplicate):
    with closing(sqlite3.connect(":memory:")) as db:
        db.executescript("""
            CREATE TABLE jobs(id TEXT PRIMARY KEY, allowed INTEGER, balance INTEGER);
            INSERT INTO jobs VALUES('job-1', 1, 8);
            CREATE TABLE reports(id INTEGER PRIMARY KEY, job TEXT, operation TEXT, body TEXT);
        """)
        first, original = attempt(db, deduplicate, drop=True)
        retry, returned = attempt(db, deduplicate, drop=False)
        count, spent = db.execute(
            "SELECT (SELECT count(*) FROM reports), 8-balance FROM jobs").fetchone()
        expected = (1, 4, True) if deduplicate else (2, 8, False)
        if first != retry or (count, spent, original == returned) != expected:
            raise RuntimeError("unexpected ledger or receipt")
        print(f"{'With operation lookup' if deduplicate else 'Blind retry'}: "
              f"{count} published, {spent} spent, {original} -> {returned}")
        if deduplicate:
            changed = publish(db, retry[:2] + ["four files"])
            with db:
                db.execute("UPDATE jobs SET allowed=0")
            denied = publish(db, retry)
            if (changed, denied) != ("conflict", "refused"):
                raise RuntimeError("expected conflict and refusal")
            print(f"Changed payload: {changed}. After revocation: {denied}.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--worker"]:
        sys.exit(worker())
    experiment(False)
    experiment(True)
