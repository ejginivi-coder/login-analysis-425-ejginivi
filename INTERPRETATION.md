# Findings and Interpretation

**Course/NetID:** ACC 425, ejginivi

This file is entirely yours — `bot.py` never reads or writes it. `FACTS.md`, the CSVs, and the charts are the computed half of this lab; this file is the judgment half. Replace every bracketed placeholder below with your actual answer. A few sentences per item is normally enough.

## Part 2 — Logins by day of week

Yes, the pattern makes sense for a company whose staff work a normal Monday–Friday week. Each weekday carries about 18–19.5% of all attempts (232k–252k), while Saturday drops to 4.64% and Sunday to 1.72%. Some weekend activity is expected (people catching up, on-call or support staff), so the small weekend numbers aren't a red flag on their own, but weekend logins are a smaller pool that would be worth checking later for unusual users or locations.

The chart makes the weekday-versus-weekend split obvious at a glance — the two short bars stand out immediately, where in the table you have to read and compare seven numbers. It also shows that the five weekdays are roughly level, with no single weekday standing out. The exact counts are still easier to read from the table, so the two work best together.

## Part 3 — The failure-rate list

[What did you notice at the very top of the username failure-rate ranking, and why is it suspicious?]

**Post-termination logins:** [A sentence or two describing what you found.]

**Inactive accounts (30+ days, not terminated):** [A sentence or two describing what you found.]

**Non-employee logins:** [A sentence or two describing what you found.]

## Part 4 — Who deleted the records

Your candidate and one-sentence reasoning:

[Your answer and reasoning.]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 5 — Holidays

Your baseline/expectation and what the bot found:

[What did you expect, and what did the bot compute?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 6 — Travel distance

Your threshold and what the bot flagged:

[What threshold or rule did you use, and how many pairs did it flag?]

The agent's take:
- Agent's answer: [paste it]
- Do you agree? [yes/no, and why or why not]

## Part 7 — What we found on our own

[What did you look for? What (if anything) did you find? Do you think it's worth escalating? What's one additional check that would help you decide?]
