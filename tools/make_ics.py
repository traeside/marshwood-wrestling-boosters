#!/usr/bin/env python3
"""Rebuild schedule.ics and tournament.ics from the schedule array in index.html.
Run from the repo root after changing the schedule: python3 tools/make_ics.py"""
import re, json, datetime as dt
h = open('index.html', encoding='utf-8').read()
E = json.loads(re.search(r'var E=(\[\[.*?\]\]);', h).group(1))
TZ = """BEGIN:VTIMEZONE
TZID:America/New_York
BEGIN:DAYLIGHT
TZOFFSETFROM:-0500
TZOFFSETTO:-0400
TZNAME:EDT
DTSTART:19700308T020000
RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=2SU
END:DAYLIGHT
BEGIN:STANDARD
TZOFFSETFROM:-0400
TZOFFSETTO:-0500
TZNAME:EST
DTSTART:19701101T020000
RRULE:FREQ=YEARLY;BYMONTH=11;BYDAY=1SU
END:STANDARD
END:VTIMEZONE"""
def esc(s): return s.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')
def fold(line):
    out = []
    while len(line.encode()) > 74:
        out.append(line[:70]); line = ' ' + line[70:]
    out.append(line); return '\r\n'.join(out)
def cal(events, name):
    L = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Marshwood Wrestling Boosters//EN', 'CALSCALE:GREGORIAN', 'X-WR-CALNAME:' + name, 'X-WR-TIMEZONE:America/New_York'] + TZ.split('\n')
    L += events + ['END:VCALENDAR']
    return '\r\n'.join(fold(l) for l in L) + '\r\n'
STAMP = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
def allday(uid, start, end, title, loc, desc):
    e = dt.date.fromisoformat(end) + dt.timedelta(days=1)
    return ['BEGIN:VEVENT', 'UID:' + uid, 'DTSTAMP:' + STAMP, 'DTSTART;VALUE=DATE:' + start.replace('-', ''), 'DTEND;VALUE=DATE:' + e.strftime('%Y%m%d'), 'SUMMARY:' + esc(title), 'LOCATION:' + esc(loc), 'DESCRIPTION:' + esc(desc), 'END:VEVENT']
ev = []
for d1, d2, title, time, loc in E:
    home = '(home)' in title
    t = title.replace(' (home)', '')
    summ = 'Marshwood Wrestling: ' + t + (' (home)' if home else '')
    uid = 'mw-' + d1 + '-' + re.sub(r'\W+', '', t).lower() + '@marshwoodwrestling.app'
    desc = 'Marshwood/Traip varsity wrestling. Schedule: https://marshwoodwrestling.app/#schedule'
    if d2:
        ev += allday(uid, d1, d2, summ, loc, desc); continue
    if 'TBA' in time:
        ev += allday(uid, d1, d1, summ, loc, desc); continue
    tm = dt.datetime.strptime(time, '%I:%M %p').time()
    start = dt.datetime.combine(dt.date.fromisoformat(d1), tm)
    big = re.search(r'Tournament|Duals|Championship|Regional|SWAT|Invitational', t)
    end = start + dt.timedelta(hours=6 if big else 2.5)
    f = '%Y%m%dT%H%M%S'
    ev += ['BEGIN:VEVENT', 'UID:' + uid, 'DTSTAMP:' + STAMP, 'DTSTART;TZID=America/New_York:' + start.strftime(f), 'DTEND;TZID=America/New_York:' + end.strftime(f), 'SUMMARY:' + esc(summ), 'LOCATION:' + esc(loc), 'DESCRIPTION:' + esc(desc), 'END:VEVENT']
open('schedule.ics', 'w', newline='').write(cal(ev, 'Marshwood Wrestling 2026-27'))
t = allday('mw-2027-01-24-mattrix@marshwoodwrestling.app', '2027-01-24', '2027-01-24', 'Matt T. Rix Memorial Tournament', 'Marshwood High School, 260 Dow Hwy, South Berwick, ME', 'Annual youth wrestling tournament (Pre-K through 8th grade), a co-fundraiser with the Marshwood Little Hawks. Start time and registration: https://events.flowrestling.org/event/8f65d744-91a9-41a7-b4e7-8b23780723b1/summary')
open('tournament.ics', 'w', newline='').write(cal(t, 'Matt T. Rix Memorial Tournament'))
print(len(ev) and 'ok', len([x for x in ev if x == 'BEGIN:VEVENT']), 'schedule events')

# Girls varsity schedule. Keep in sync with the Girls varsity schedule section in index.html.
G = [("2026-12-18", "2026-12-19", "Lowell Holiday Tourney", "9:00 AM", "Tsongas Center, Lowell"),
     ("2026-12-29", "", "Noble Invitational", "9:00 AM", "Noble High School"),
     ("2027-01-18", "", "Skowhegan Tourney", "Time TBA", "Skowhegan Area High School"),
     ("2027-02-16", "", "Girls State Championship", "10:00 AM", "Windham HS"),
     ("2027-03-06", "2027-03-07", "New England Champs", "10:00 AM", "Providence Career & Technical, Providence, RI")]
gev = []
for d1, d2, title, time, loc in G:
    summ = 'Marshwood Girls Wrestling: ' + title
    uid = 'mwg-' + d1 + '-' + re.sub(r'\W+', '', title).lower() + '@marshwoodwrestling.app'
    desc = 'Marshwood girls varsity wrestling. Schedule: https://marshwoodwrestling.app/#girls-schedule'
    if d2 or 'TBA' in time:
        gev += allday(uid, d1, d2 or d1, summ, loc, desc); continue
    start = dt.datetime.combine(dt.date.fromisoformat(d1), dt.datetime.strptime(time, '%I:%M %p').time())
    end = start + dt.timedelta(hours=6)
    f = '%Y%m%dT%H%M%S'
    gev += ['BEGIN:VEVENT', 'UID:' + uid, 'DTSTAMP:' + STAMP, 'DTSTART;TZID=America/New_York:' + start.strftime(f), 'DTEND;TZID=America/New_York:' + end.strftime(f), 'SUMMARY:' + esc(summ), 'LOCATION:' + esc(loc), 'DESCRIPTION:' + esc(desc), 'END:VEVENT']
open('girls.ics', 'w', newline='').write(cal(gev, 'Marshwood Girls Wrestling 2026-27'))
print(len([x for x in gev if x == 'BEGIN:VEVENT']), 'girls events')
