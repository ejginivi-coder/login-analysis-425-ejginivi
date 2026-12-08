# Findings and Interpretation

**Course/NetID:** ACC 425, ejginivi

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

Yes, the pattern makes sense for a company whose staff work a normal Monday–Friday week. Each weekday carries about 18–19.5% of all attempts (232k–252k), while Saturday drops to 4.64% and Sunday to 1.72%. Some weekend activity is expected (people catching up, on-call or support staff), so the small weekend numbers aren't a red flag on their own, but weekend logins are a smaller pool that would be worth checking later for unusual users or locations.

The chart makes the weekday-versus-weekend split obvious at a glance — the two short bars stand out immediately, where in the table you have to read and compare seven numbers. It also shows that the five weekdays are roughly level, with no single weekday standing out. The exact counts are still easier to read from the table, so the two work best together.

## Part 3 — The failure-rate list

The top of the list is `Admin`, with a 100% failure rate: 1,277 attempts, not one successful, and it isn't in the employee file at all. That is suspicious because it looks like someone guessing passwords for a generic administrator account from outside the company (the attempts come from 42 different countries). Second place, EJeanneau51 at 82% failures over 10,526 attempts, is also far above everyone else (the next user is 57%) and worth following up.

**Post-termination logins:** 4,595 logins by 5 employees came at least one day after their EndDate. Four left between late September and late November 2022 and kept logging in for days to weeks afterward, but KMathwen54 (Kameko Mathwen) was terminated in September 2013 and made 3,255 attempts (2,289 successful) across the whole May–November 2022 period.

**Inactive accounts (30+ days, not terminated):** Two employees with no EndDate haven't logged in for 30+ days as of December 1, 2022: AFilon70 (last login August 16, 107 days) and EJeanneau51 (last login October 17, 45 days).

**Non-employee logins:** 1,277 attempts used a username not in the employee file, all of them `Admin`; none succeeded and all 1,277 failed. The failures come from 42 countries, led by China (220), Canada (168) and Germany (159).

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

KMathwen54 (Kameko Mathwen) — a former employee terminated in 2013 whose account was still logging in successfully throughout 2022, and who was active on 8 of the 13 days when log entries went missing, which gives both access the account shouldn't have and a motive to cover tracks.

The agent's take:
_(Answered by Claude Code in the same session that built bot.py, not in a separate Claude in Chat conversation with POLICY.md attached.)_

- Agent's answer: KMathwen54's account belongs to someone terminated in September 2013, yet it logged in 3,255 times (2,289 successfully) between May and November 2022 and was active on 8 of the 13 days when LogEntry numbers went missing — no other post-termination user was active on any of them. That combination of access the company should already have revoked and presence when records disappeared makes this account the most likely source, though it does not prove who was behind the keyboard. Additional test: pull the system's own audit trail of deletions (database or admin logs) for those 13 dates and check which account or session ran the deletes, and whether the deleted LogEntry numbers fall inside KMathwen54's active sessions.
- Do you agree? Yes. The post-termination access alone is a control failure, and the overlap with the gap days is a pattern no other account shows. I'd still hold back from calling it proven until the deletion audit trail confirms it, because many active employees were also logged in on those days and the account could have been taken over by someone else.

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

Since the company is closed, I expected each holiday to have only a small fraction of a normal day's attempts. My baseline is the average for the same weekday (all other Mondays, or all other Thursdays for Thanksgiving). Memorial Day (164), Labor Day (169) and Thanksgiving (180) all came in at about 2% of baseline, as expected. Independence Day did not: 8,533 attempts, 105% of a normal Monday, with a 99% failure rate — 8,445 of them were from one user, EJeanneau51, and 8,444 came from North Korea. Without that user, July 4 had only 88 attempts, in line with the other holidays.

The agent's take:
_(Answered by Claude Code in the same session that built bot.py, not in a separate Claude in Chat conversation with POLICY.md attached.)_

- Agent's answer: Independence Day (July 4) doesn't match. It had 8,533 attempts, 105% of a normal Monday, while the other three holidays were around 2% of baseline. The breakdown shows why: 8,445 attempts (99%) came from one user, EJeanneau51, and 8,444 of them came from North Korea, almost all failures; without that user, July 4 had only 88 attempts, in line with the other holidays. I'd investigate it as an attack on that account: whether it was locked or its password reset, why it kept accepting attempts, whether the one successful login that morning (from Illinois) was the real employee, and why those records' timestamps are out of order with their LogEntry numbers.
- Do you agree? Yes. The holiday breakdown makes it clear the spike isn't employees working on a day off — it's one account targeted from abroad. The follow-up questions about the account being locked and the out-of-order timestamps are the right next steps.

## Part 6 — Travel distance

Your threshold and what the bot flagged:

I compared each user's consecutive U.S. logins (in time order) and flagged a pair if the two locations were more than 100 miles apart and the implied speed was over 100 mph, i.e. faster than anyone could drive, so it would take a flight, a VPN, or a second person on the account. The 100-mile floor avoids flagging small jumps from imprecise IP locations. This flagged 31 pairs, none of them on the same day, and every one belongs to MPiddlesden66, who repeatedly switches between Illinois and California (about 1,780 miles) within 8–17 hours, typically logging in just before 8 a.m. in both places.

The agent's take:
_(Answered by Claude Code in the same session that built bot.py, not in a separate Claude in Chat conversation with POLICY.md attached.)_

- Agent's answer: A flagged pair is explainable when the speed is possible for a real trip (a flight), it happens once or occasionally, and the locations are ones the user normally uses; it's worth investigating when it repeats in a pattern no person could keep up, when the two locations are used on alternating days, or when one side is a place the user never otherwise logs in from. Here all 31 pairs are one user, MPiddlesden66, switching between Illinois and California about 1,780 miles apart, 31 times in seven months, almost always on weekdays — which looks less like travel and more like two people (or one person plus a VPN) sharing the account. Three calls: (1) June 16, 11:46 p.m. Illinois → June 17, 7:53 a.m. California (1,782 miles, 8.1 hours, 220 mph): investigate — it would need an overnight cross-country flight and a login right on arrival. (2) June 13, 11:10 p.m. California → June 14, 7:49 a.m. Illinois (1,766 miles, 8.6 hours): investigate — same pattern in the other direction three days earlier, which makes a real round trip very unlikely. (3) Nov 3, 2:07 p.m. Illinois → Nov 4, 7:48 a.m. California (1,771 miles, 17.7 hours): explainable on its own — an afternoon flight and a morning login is a normal trip — but it should be reviewed as part of the same account-sharing pattern.
- Do you agree? Yes. Any single pair could be a business trip, but the same two locations swapping back and forth weekly isn't travel. I'd confirm with IT whether MPiddlesden66 uses a VPN that exits in California, which could explain it innocently, before escalating it as account sharing.

## Part 7 — What we found on our own

I looked for successful logins that came right after a long run of failed attempts by the same user, since a success after many failures can mean someone finally guessed the password. Normally this doesn't happen: 98.91% of the 1,035,745 successful logins came after 0–2 failures in a row, and the typical user's longest failure streak is 4. Ten successes by 8 users came after 10 or more failures. Nine of them look innocent: the failures were from the user's usual U.S. location and usually the same IP as the success, and most of the runs stretch overnight (failures in the afternoon, success the next morning), which looks like someone forgetting a password rather than an attack. The one I would escalate is EJeanneau51: 8,444 failures from 100 different North Korean IP addresses on July 4, followed by a success from an Illinois IP that wasn't part of the attack — and that account then stopped logging in after October 17. One additional check: confirm with the company whether EJeanneau51's password was reset (or the account locked) after July 4, and whether that 8:24 a.m. Illinois login came from the real employee's usual device and IP.
