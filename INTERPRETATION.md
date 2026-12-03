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
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

Since the company is closed, I expected each holiday to have only a small fraction of a normal day's attempts. My baseline is the average for the same weekday (all other Mondays, or all other Thursdays for Thanksgiving). Memorial Day (164), Labor Day (169) and Thanksgiving (180) all came in at about 2% of baseline, as expected. Independence Day did not: 8,533 attempts, 105% of a normal Monday, with a 99% failure rate — 8,445 of them were from one user, EJeanneau51, and 8,444 came from North Korea. Without that user, July 4 had only 88 attempts, in line with the other holidays.

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 6 — Travel distance

Your threshold and what the bot flagged:

I compared each user's consecutive U.S. logins (in time order) and flagged a pair if the two locations were more than 100 miles apart and the implied speed was over 100 mph, i.e. faster than anyone could drive, so it would take a flight, a VPN, or a second person on the account. The 100-mile floor avoids flagging small jumps from imprecise IP locations. This flagged 31 pairs, none of them on the same day, and every one belongs to MPiddlesden66, who repeatedly switches between Illinois and California (about 1,780 miles) within 8–17 hours, typically logging in just before 8 a.m. in both places.

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

I looked for successful logins that came right after a long run of failed attempts by the same user, since a success after many failures can mean someone finally guessed the password. Normally this doesn't happen: 98.91% of the 1,035,745 successful logins came after 0–2 failures in a row, and the typical user's longest failure streak is 4. Ten successes by 8 users came after 10 or more failures. Nine of them look innocent: the failures were from the user's usual U.S. location and usually the same IP as the success, and most of the runs stretch overnight (failures in the afternoon, success the next morning), which looks like someone forgetting a password rather than an attack. The one I would escalate is EJeanneau51: 8,444 failures from 100 different North Korean IP addresses on July 4, followed by a success from an Illinois IP that wasn't part of the attack — and that account then stopped logging in after October 17. One additional check: confirm with the company whether EJeanneau51's password was reset (or the account locked) after July 4, and whether that 8:24 a.m. Illinois login came from the real employee's usual device and IP.
