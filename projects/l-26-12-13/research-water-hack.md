# lv01 research: Dragos report on water-utility hacks
Read 9 Dec 2026 (secondary sources only; Dragos primary, WIRED, NPR unread). Labels FACT / CLAIM / REPORTED / UNVERIFIED.

## Background
Water plants run on programmable logic controllers (PLCs). Iranian-linked CyberAv3ngers hit Unitronics PLCs in Nov 2023 (Aliquippa, Pennsylvania): background from memory, UNVERIFIED in this session's pages.
Context: the US and Israel have been at war with Iran since 28 Feb 2026 (see research-gulf).

## This week
- FACT (three secondary pages): Dragos published the report 9 Dec 2026.
- REPORTED: malware called TURNTAG, the tenth known ICS malware, used by a newly tracked group Dragos calls STRUVITE; tracking began March 2026. Python-based, built on an open-source library; needs no exploit; talks directly to internet-exposed Rockwell controllers.
- REPORTED: wave 1 locked out operators on about 2,000 MicroLogix units at 100+ US utilities (26-27 July); wave 2 used TURNTAG on about 300 CompactLogix, about 97% showed modified values (Mallory summary).
- REPORTED: more than 100 US water utilities in at least nine states (political.org, Oossa); one earlier summary said seven (conflict). Activity in 24+ countries across water, oil and gas, manufacturing.
- REPORTED: a Georgia utility lost pressure and issued a boil-water notice; one plant taken fully offline. No page says water was harmed. Minnesota officials: 30+ community systems hit 26-27 July.
- CLAIM (Dragos, Oossa): script likely partly written by an LLM judging by comment style; no evidence an AI agent ran the attacks.
- CLAIM (Jay Deen, Dragos): "It shows how low the barrier to entry has become for adversaries to start attacking critical infrastructure at scale."
- REPORTED: a CSIS analysis found most attacks had minimal consequences (CSIS unread).

## Attribution (CONFLICT, say so)
Sources disagree whether the US government has publicly attributed. REPORTED: joint advisory (summary dates it 22 Jul) says Iranian-affiliated actors exploited exposed Rockwell PLCs since March, similar to CyberAv3ngers/IRGC. CLAIM (Dragos): technical overlap with CyberAv3ngers but no clear link. A Telegram channel tied to CyberAv3ngers claimed it (Oossa).

## What to do
CLAIM (Deen): take exposed controllers off the internet and segment them.

## To do
Read Dragos blog dragos.com/blog/turntag-ics-malware-struvite, WIRED, NPR, the CISA advisory; name the Georgia utility.

## Sources
[POL] political.org 2026/12/09 dragos-research...; [MAL] mallory.ai story 01a25b1f...; [OSS] oossa.com iranian-hackers-used-simple...
