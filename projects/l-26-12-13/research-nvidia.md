# lv01 research: Nvidia, Megaspeed and the chip-smuggling case (Wed 9 Dec 2026, second pass)
Labels (research-desk): **FACT** reported as fact by reliable outlets or read in a primary document; **ALLEGATION** what a prosecutor or official says, not proven; **CLAIM** what a named person said; **REPORTED** one outlet's sourced account; **UNVERIFIED** one weak source or conflicting (leave out of the script or say "reportedly"). Real people: accusations are their sources' words, with the denial right after; no personal-life detail beyond what the story needs; no photos or AI faces of real people (loft, cards, documents, charts instead).

**What I have now read in full (9 Dec):** the March 2026 indictment (US v. Liaw, Chang, Sun, 26 Cr. 100 (ER), Doc. 2 filed 17 Mar 2026, 21 pages, text layer) and the 8 Dec 2026 superseding indictment (S2 26 Cr. 100 (ER), 14 pages, scanned, read by on-device text recognition so a few words in my notes may be off by a letter: quotes below were checked against the page text). Also read: CNBC 4 Dec live blog, CNBC 7 Dec (Teter), CBS 6 Dec (Alice Huang), BIS press release of 13 Jan 2026, Akin Gump summary of the Nov 2026 BIS rule, parts of Nvidia's 10-Q. **Could not read:** Federal Register pages (blocked by the site), the Nvidia 10-Q risk factors and China revenue, the NYT stories (not fetched), PC Gamer, SCMP, The Hill. Nothing from those is used as fact.

## The story in one paragraph (draft, for the script)
Nvidia's chips train the world's best AI, so the US restricts which ones China may buy. Prosecutors say that since 2024 people at a US server maker, Super Micro, helped route billions of dollars of Nvidia-powered servers to China through Southeast Asian middlemen, hiding it with fake paperwork and, in audits, dummy servers. On 8 December 2026 they added a Chinese executive working for Megaspeed, Shuwei "Sam" Shao, to the case. Nvidia and its chief executive are not charged: the Attorney General said on 6 December prosecutors have no evidence to charge them. But Jensen Huang told House committees behind closed doors that he could not recall key details about Megaspeed, and his own general counsel's account differs from his on timing. Huang says Nvidia followed the law. Megaspeed denies wrongdoing.

## Background timeline (dated, sourced)
| Date | Event | Label | Source |
|---|---|---|---|
| Oct 2022 | Commerce (BIS) imposes licence requirements on advanced AI chips to China and Hong Kong | FACT (March indictment para 6: "beginning in or about October 2022") | [IND1] |
| 2023 | BIS "substantially tightened" chip and server controls, extending them to indirect transfers via third countries | FACT (indictment para 7; exact October 2023 date not read in a primary rule) | [IND1] |
| Mar 2023 | Megaspeed incorporated in Singapore after its predecessor was bought by "Owner-1" (CBS and Wikipedia say this matches Alice Huang; the indictment does not name her) | ALLEGATION / REPORTED | [IND2], [CBS], [WIKI] |
| Nov 2023 | Megaspeed acquired by a Singapore holding company; Owner-1 steps down as controlling and managing director but "maintained a leadership role"; around then Megaspeed told Nvidia it had a Chinese tech conglomerate as "anchor customer" and gained preferred access as a cloud partner (14 Nov 2023 Nvidia Cloud Partner per Wikipedia) | ALLEGATION (indictment) | [IND2], [WIKI] |
| 2024 | Scheme begins "in or about 2024" per both indictments; Chang (Super Micro Taiwan general manager) agrees with an executive of "Company-1", a Southeast Asian firm, to use it as a pass-through | ALLEGATION | [IND1] |
| Jun 2024 | Liaw (Super Micro co-founder, board member, senior VP) thanks Company-1's executive for "help for June" quarter-end sales and promises "in return" to "help [Company-1] the whole year" | ALLEGATION | [IND1] |
| Oct 2024 | Super Micro compliance team pauses shipments and audits Company-1; Chang arranges a "friendly" auditor; Liaw urges compliance to "speed this process up" | ALLEGATION | [IND1] |
| Dec 2024 | Liaw texts Company-1: "Roughly how many you can take by January? ..." to win B200 allocation from Nvidia ("the only way to have [Nvidia] to promise the B200 allocation so far as I know") | ALLEGATION (quote) | [IND1] |
| Jan 2025 | 14 Jan: Liaw sends link to the White House release on the new AI export rule due 13 May 2025, writes "We need to speed these up before May 13!"; 17 Jan: "We can ship all your 512 x B200 by Feb." Early Jan: Shao visits Super Micro's California office and meets Liaw; 10 Jan Liaw asks Sun to use a Japanese firm to get 1,000+ servers for Shao | ALLEGATION | [IND1], [IND2] |
| Feb 2025 | Super Micro places Megaspeed on a compliance hold and never onboards it as a customer (superseding indictment; resolves the earlier CNBC/CBS conflict: the **US manufacturer**, not Nvidia). Shao begins ordering through Company-1 with purchase orders falsely naming Company-1 as end user | ALLEGATION | [IND2] |
| 1 Mar 2025 | Company-1's executive tells Liaw "I'm very concerned" after a news item on chip-smuggling arrests; Liaw replies the people "were interviewed by BIS/Singapore" | ALLEGATION | [IND1] |
| Apr 2025 | Super Micro compliance pauses shipments again, then releases the account on ~18 Apr; Sun texts "Passed!!!"; between late Apr and mid-May 2025 Company-1 buys at least about **$510 million** of US-assembled Nvidia B200/H200 servers, sent on to China. Also in April, US tells Nvidia H20 needs a licence | ALLEGATION (indictment) / FACT (H20) | [IND1], [PF] |
| May 2025 | Biden-era diffusion rule rescinded/not enforced; Commerce asks Nvidia for sales records | FACT as reported | [CBS], [WIKI] |
| **Jun 2025** | **Nvidia puts Megaspeed on its no-sell list** (superseding indictment: "in or about June 2025"; CNBC, PolitiFact, Wikipedia agree). **Conflict:** Nvidia general counsel Teter says he ordered the block in **October 2025** after Megaspeed denied Nvidia access to Malaysian facilities for a compliance check (see below) | FACT as reported / CLAIM conflict | [IND2], [CNBC7] |
| Jul to Aug 2025 | Per superseding indictment Liaw invites Shao to order 256 B300 servers (26 Jul), one unit roughly $5 million; 15 Aug Shao says he is applying for two to test, via another company, "a strategy meant to conceal" the buyer was Megaspeed. Jul to Aug: Sun, Chang stage about 2,107 dummy servers in three warehouses for Super Micro's audit (completed 14 Aug); Liaw: "That's spectacular!" | ALLEGATION | [IND1], [IND2] |
| 15 Aug 2025 (approx.) | Commerce lets some H20 sales resume with 15% of revenue to the government (NPR, 11 Aug) | FACT as reported | [PF] |
| 20 Aug 2025 | BIS tells Super Micro it believes Company-1 is diverting servers and requests a compliance hold on all shipments; later schedules an on-site check | ALLEGATION (indictment); hold "not lifted" as of March | [IND1] |
| 30 Aug 2025 | Megaspeed says Alice Huang left the company (statement 15 Nov 2026) | CLAIM | [CBS6] |
| Oct 2025 | 13 Oct: Liaw texts Shao a screenshot of a news story headlined "A Mystery C.E.O. and Billions in Sales: Is China Buying Banned Nvidia Chips?"; Shao answers with a sobbing emoji. Sen. Tom Cotton writes Lutnick asking for a Megaspeed investigation | ALLEGATION (texts) / FACT (letter) | [IND2], [COTTON] |
| 18 to 19 Dec 2025 | Sun and a broker use a hair dryer to move labels onto dummy servers; next day Sun poses as "Michael", an assistant from the company's law firm, during the Commerce officer's inspection | ALLEGATION | [IND1] |
| 8 Dec 2025 | President Trump announces H200 sales to China with the US taking 25% | FACT (stated on the BIS press page) | [BIS] |
| 13 Jan 2026 | BIS rule: licence applications for Nvidia H200, AMD MI325X and similar chips to China reviewed case by case, if (a) it does not reduce global chip capacity for US customers, (b) the Chinese buyer screens customers, (c) independent third-party testing in the US. Effective on Federal Register publication (FR doc 2026-00789; publication date not read) | FACT | [BIS] |
| 17 Mar 2026 | **Sealed indictment**, SDNY: Liaw, Chang, Sun; three counts (conspiracy to violate the Export Control Reform Act; to smuggle; to defraud the US); "at least approximately **$2.5 billion**" of servers sold to Company-1 since 2024; forfeiture sought. Later: Liaw pleads not guilty; Chang a fugitive; Sun pleaded guilty (CBS/Fortune) | FACT (charges) / ALLEGATION (conduct) | [IND1], [CBS] |
| Jun 2026 | US Department of War adds "Conglomerate-1" (Megaspeed's alleged anchor customer) to its list of Chinese military companies; the company is challenging it in federal court | FACT (stated in footnote 2 of the superseding indictment) | [IND2] |
| 29 Oct 2026 | NYT: US intelligence officials determined Alice Huang gave information to Chinese intelligence | REPORTED (accounts differ later) | [PF] |
| 12 Nov 2026 | Singapore announces investigations into Alice Huang and six others | REPORTED | [WIKI] |
| 16 to 19 Nov 2026 | BIS "Addressing Remote Access to Advanced Semiconductors" interim final rule released 16 Nov, effective on publication 19 Nov, comments due 19 Jan 2027 (see below) | FACT (law-firm summary; FR page blocked) | [AKIN] |
| 23 Nov 2026 | Nvidia's chief executive reinstated by the board after a resignation episode (sources differ on wording: do not script it) | UNVERIFIED wording | [CNBC9], [PF] |
| 1 Dec 2026 | Huang's closed-door House interview (Foreign Affairs and China Select), about 12 hours; written remarks: Nvidia broke no laws, "Megaspeed did not divert chips to China, to the best of my knowledge" | FACT (session) / CLAIM (words) | [CNBC5], [PF] |
| 2 Dec 2026 | Nvidia general counsel Tim Teter's closed-door House interview | FACT | [CNBC7] |
| 3 Dec 2026 | Public Senate Banking hearing; Huang says he did not believe Alice Huang was a Chinese intelligence asset or spy | CLAIM | [CBS], [CNBC4] |
| 4 to 5 Dec 2026 | 253-page Huang transcript released: "I do not recall" about 140 times, "I don't know" over 120 (CNBC tally). 5 Dec: CIA Director John Ratcliffe says US agencies had been tracking Alice Huang and China's efforts to obtain restricted Nvidia chips | CLAIM | [CNBC5], [CNBC4] |
| 6 Dec 2026 | CBS: FBI examining whether Alice Huang violated the foreign-agent law (FARA) or 18 USC 951; separate from the export probe; not charged. Attorney General Todd Blanche (Face the Nation): "no evidence to charge the Nvidia CEO or anyone else at the chipmaker"; "I don't even know that she is a spy." Sen. Mark Warner: intercepted communications, calls Huang's Senate testimony "not credible", says Nvidia had "only 26 compliance staff" | CLAIM / REPORTED | [CBS6] |
| 7 Dec 2026 | Teter transcript released; Reps. Mast and Moolenaar: his explanations "left us with more questions on how Jensen Huang was running his company" | CLAIM | [CNBC7] |
| **8 Dec 2026** | **Superseding indictment (S2, 26 Cr. 100) unsealed**: Liaw, Chang and Shuwei "Sam" Shao (Sun no longer named); same three counts: conspiracy to violate export law (max 20 years), to smuggle (5), to defraud (5). Shao is a fugitive. NYT same day: Megaspeed executives had contact with China's Ministry of State Security (REPORTED; Megaspeed and China deny) | FACT (charges) / ALLEGATION | [IND2], [CNBC8], [FORT] |
| 9 Dec 2026 | Super Micro identifies itself as the unnamed US server maker; Megaspeed says Shao is not and has never been an employee | REPORTED | [FORT], [CNBC9] |
| **Thu 10 Dec** | **Huang's closed-door classified briefing, House Intelligence Committee** | scheduled | [CNBC4] |
| **17 Dec** | **Lutnick public hearing** | scheduled | [CBS] |

## What the 8 Dec superseding indictment says (read in full; allegations, not proven)
- Opening: the US "has been at the forefront" of developing "Super Intelligence (SI)" technology; export licences for China since about 2022; the defendants "conspired to divert to the PRC massive quantities of export-controlled SI technology, including to a Chinese technology conglomerate with ties to the PRC military." (The indictment uses "SI" where reporters say AI chips.)
- Who: Liaw and Chang (Super Micro employees at the time) and Shao, who "worked on behalf of Megaspeed International Pte. Ltd.", a Singapore firm that "purports to provide legitimate cloud computing services but also facilitates the diversion of export-controlled" technology to China.
- Shao "primarily works with Megaspeed to finance its procurement of servers and coordinate the servers' shipment to China" and is CEO and owner of a Chinese electronics company affiliated with Megaspeed and the Chinese military, which holds a controlling interest in a firm making radar and missile components. Leasing projects "often serve as a front".
- Method: Megaspeed could not pass Super Micro's compliance (hold since Feb 2025); Shao ordered through other companies (Company-1 and a Japanese firm); purchase orders falsely named Company-1 as end user; customers included "Conglomerate-1" and "Conglomerate-2". Liaw "admitted in private messages" Megaspeed was the downstream buyer.
- Quotes (ALLEGATION, from texts; many in Chinese, described "based on draft machine translations"): Liaw, 1 Apr 2025: "Thank you so much for bringing big business!"; "Shipping will be harder in May"; 22 Apr: asks Sun to get Company-1 to order **1,000 servers** with B200 GPUs "should be given to Mr. Sam"; 3 May: "these 625 units are in real danger"; 26 Jul: "Boss, can you quickly order 256 servers? Catch up the early market share!"
- Not in the document: Nvidia is not a defendant, is not accused, and the superseding indictment's only statements about Nvidia are that Megaspeed told Nvidia of its anchor customer (Nov 2023) and that Nvidia put Megaspeed on a no-sell list in or about June 2025. Alice Huang is not named (an "Owner-1" appears).
- Counts and law: ECRA, 50 USC 4819; smuggling and fraud conspiracies under 18 USC 371; forfeiture of proceeds.

## What the 17 Mar 2026 indictment says (read in full; allegations)
- "U.S. Manufacturer" (San Jose, publicly traded; Super Micro per its own statement) and "Company-1" (Southeast Asia pass-through; **not named and not obviously Megaspeed**: the later indictment has Shao ordering *through* Company-1). Liaw: co-founder, board member, SVP Business Development; Chang: general manager, Taiwan office; Sun: "third-party broker and fixer".
- At least about **$2.5 billion** of servers sold to Company-1 since 2024; between late April and mid-May 2025 alone about **$510 million** of US-assembled Nvidia servers (B200 and H200). Company-1 ranked **11th most profitable customer** of the manufacturer in a Q4 FY2024 internal spreadsheet (about $99.7 million that quarter) "alongside major U.S. technology and social media companies", though it "did not have the capacity to store or use" the servers.
- Concealment: shipments repackaged in "unmarked boxes"; falsified data-centre lease agreements; **"dummy" servers** with US-manufacturer labels and boxes (labels cut and stuck on with a hair dryer) staged in rented warehouses; a compliance auditor allegedly off-site "enjoying entertainment paid for by Company-1" while photos were sent; encrypted messaging apps to draft false answers; Sun's staging team estimated "100 people in total" plus forklifts and a shuttle bus (28 Jul 2025).
- Concern shown: 6 Aug 2025 Liaw answered a DOJ press release about chip-smuggling arrests with "sobbing emojis".
- As of the March filing, BIS "has not lifted its request for a hold" on shipments to Company-1.

## Nvidia, Huang and the competing accounts (CLAIMS)
- **Huang (House, 1 Dec, per transcript):** "I didn't know until later, quite a bit later, in fact" about the Megaspeed block; "Eventually, we put them on a no-sell list ... I don't recall knowing what the reason was"; "nobody asked me"; "By the time that they put Megaspeed on a no-sell, they were quite a small customer of ours"; compliance "found no evidence to substantiate the claims"; admits chip diversion and smuggling exist and that he knew by early 2026; "nobody knew about my personal relationship with Alice" (CNBC quote; context to confirm before any use). Nvidia's compliance team is "about 50 people" led by Teter. On the 25% H200 cut: "a licensing fee for inspecting the technology"; Nvidia had never before paid the government a share of revenue.
- **Teter (2 Dec, per transcript released 7 Dec):** he personally ordered the Megaspeed sales block in **October 2025**, after Megaspeed refused Nvidia access to facilities in Malaysia for a compliance check; told Huang "right away": "I told him that we should do it, and he accepted it. He didn't resist it at all." His team had not verified every GPU and "couldn't rule out small-scale or later diversion". He pushed back on Huang's claim that he had "ultimate control" of compliance (it was "a team and companywide effort"); on Alice Huang: "I don't know, and I hope that's what the Wachtell investigation will find out" (board-commissioned review).
- **Conflicts to say plainly on air:** (1) the no-sell date (June 2025 per the indictment, PolitiFact and CNBC; October 2025 per Teter's account of his own order: could be two different actions, an earlier listing and a later block, but no source says so: UNVERIFIED); (2) when Huang learned (Huang "quite a bit later"; Teter "right away"; CNBC frames it as a contradiction).
- **Nvidia statements:** cooperating with the government; expanded compliance (chip-location tracking, identity checks for non-US data centres, 30 Nov). CNBC live blog: Nvidia could not file a quarterly report on time and an outside investigation begun 8 Nov is "reviewing whether there have been violations of export control rules" (not confirmed from the filing; the 10-Q I read, quarter ended 26 Jul 2026, has no Megaspeed or investigation text in Notes 1 to 13).
- **Megaspeed:** denies wrongdoing; Shao "not and has never been an employee"; Alice Huang left 30 Aug 2025. China's foreign ministry (Guo Jiakun): claims "baseless" (CBS).
- **Officials:** Blanche, Warner, Ratcliffe, Warren (willing to consider a criminal referral), Sen. Tim Scott (ordered Nvidia to preserve Megaspeed records): see timeline. Rep. Mast (30 Nov): Huang has "done everything possible to work around U.S. export controls". White House: the most advanced chips must go to US companies.

## Export-control rules (what is verified)
- **Jan 2026 (BIS):** see timeline. FACT from the BIS page.
- **Nov 2026 remote-access rule (Akin Gump summary, 20 Nov; FR page not readable):** released 16 Nov, effective 19 Nov, comments to 19 Jan 2027. Adds licence requirements for advanced computing items to **Indonesia, Malaysia, Singapore, Thailand and Brazil** (diversion risk; exclusion when the buyer is US-headquartered, with monthly reports); new end-use control on providing large remote compute to firms headquartered in China-linked "Country Group D:5" or Macau (12 million aggregate "total processing performance" threshold; operators must get a BIS licence within **90 days**); tighter foundry rules; formally rescinds the AI Diffusion Rule. The press release said it was "written by and at the direction of the Department of the Treasury and the National Security Council". This matters to the story because Singapore and Malaysia are where the diverted servers allegedly stopped.
- Not verified from primary pages: the exact October 2022 and October 2023 rule dates, the January 2025 diffusion rule number, the 15% (Aug 2025) arrangement beyond NPR via PolitiFact, "nearly 900,000 chips approved" (House Foreign Affairs via PolitiFact).

## Money figures (say only these)
- "billions of dollars" generally. $2.5 billion = servers sold to Company-1 (indictment, "at least approximately"). About $510 million = diverted in one month window (indictment). $99.7 million = Company-1's quarter in 2024. One B300 server about $5 million (text). Reuters' $13.3 billion and Chinese-media "240,000 chips" figures: UNVERIFIED, do not use.

## Corrections to my earlier notes
1. No-sell date: **June 2025** (indictment), not October (October 2025 was Cotton's letter, and is also Teter's date for his own order: conflict, say so).
2. The Feb 2025 hold was by Super Micro (indictment), not Nvidia.
3. "8 Dec 2025" is right for Trump's H200 announcement (BIS page); the Jan 2026 rule is dated 13 Jan 2026 (press release); CNBC's 14 Jan headline is a day later.
4. $2.5 billion went to Company-1, which is a different firm from Megaspeed as the documents describe them; do not say "Megaspeed bought $2.5 billion".
5. Alice Huang FARA/951 story is CBS of **6 Dec**, not 29 Nov. Teter's House session was **2 Dec**, not 1 Dec.
6. Sun is not a defendant in the 8 Dec indictment (and pleaded guilty per CBS).
7. "Nvidia indicted" is false: say Nvidia is not charged.

## Still unresolved (do not script as fact)
NYT 9 Nov claim that Commerce's probe was halted after a general-counsel email (not found); exact wording of Huang's job-status episode; whether the Oct 2025 block and the June 2025 no-sell are separate actions; Alice Huang's exact role (not named in either indictment); China revenue share and H20/H200 detail from the 10-Q (page cut off); FR publication dates of the rules.

## Context and connections for the video
- Why chips matter: Blackwell is Nvidia's top chip, blocked for China with its successor; H200 allowed under licence with a 25% cut to the US; H20 earlier with 15%.
- Links: AI race and the "AI limits" story (Anthropic), US-China trade and the G20, markets (Nvidia revenue $96.2 billion in the quarter to 26 Jul 2026 vs $46.7 billion a year earlier: FACT from the 10-Q), the funding fight (Lutnick hearing 17 Dec), Iran war (CNBC document: Nvidia chips and an Iranian-owned Chinese satellite: REPORTED single source).
- Where it is heading (analysis, labelled): more arrests and trial dates for Liaw (trial reported for May), possible congressional referral (Warren), more rules on remote access, Thursday's classified briefing, Lutnick 17 Dec, board review (Wachtell).

## Loft visuals and B-roll (credited, no real faces)
Story wall with the three-name case board (names as text cards), dummy-server crate on the research desk (3D), hair-dryer-and-labels prop, Singapore/Malaysia route on the video wall, indictment page screenshots (justice.gov, public document), BIS press page screenshot, CNBC and CBS headline screenshots (credited), hearing room via congress.gov pages only; chart: Nvidia quarterly revenue from the 10-Q.

## Sources
[IND1] March 2026 indictment, US v. Liaw et al., 26 Cr. 100 (ER), Doc. 2 (justice.gov PDF saved locally, read in full)
[IND2] https://www.justice.gov/ shao superseding indictment S2 26 Cr. 100 (ER), 8 Dec 2026 (justice.gov PDF saved locally, read in full by text recognition)
[BIS] https://www.bis.gov/press-release/department-commerce-revises-license-review-policy-semiconductors-exported-china
[AKIN] Akin Gump client alert, 20 Nov 2026, "BIS Issues Interim Final Rule Restricting Remote Access to Advanced Semiconductors..." (PDF saved locally)
[CNBC9] https://www.cnbc.com/2026/12/09/megaspeed-nvidia-china-spy-chip-diversion.html
[CNBC8] https://www.cnbc.com/2026/12/08/nvidia-china-chips-ceo-doj.html
[CNBC7] https://www.cnbc.com/2026/12/07/nvidia-tim-teter-congress-jensen-huang.html
[CNBC5] https://www.cnbc.com/2026/12/05/nvidia-ceo-huang-said-he-couldnt-recall-key-details-about-megaspeed.html
[CNBC4] https://www.cnbc.com/2026/12/04/jensen-huang-testimony-transcript-live-updates.html
[CBS6] https://www.cbsnews.com/news/alice-huang-justice-department-investigation-foreign-agent-violations-nvidia/
[CBS] https://www.cbsnews.com/news/chinese-executive-indictment-megaspeed-diverting-chips-china/
[PF] https://politifact.com/article/2026/dec/01/ai-chips-export-controls-nvidia/
[WIKI] https://en.wikipedia.org/wiki/Megaspeed
[FORT] https://fortune.com/2026/12/08/doj-charges-chinese-tech-executives-in-nvidia-chip-smuggling-scheme-involving-megaspeed/
[WP] https://www.washingtonpost.com/national-security/2026/12/08/chinese-ceo-helped-smuggle-nvidia-technology-china-doj-alleges/
[COTTON] https://www.cotton.senate.gov/news/press-releases/cotton-to-lutnick-investigate-chinese-government-spin-off-megaspeed-for-skirting-us-export-laws
[10Q] https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm (Notes 1 to 13 read; MD&A and risk factors not)

## 9 Dec evening update
See ../s-26-12-10/research.md: "more than 250" (not 260), Megaspeed denial about Shao, NVDA -31% YTD, Nvidia cooperation statement, Huang admission to CBS.
