COURSE = "425"
NETID = "ejginivi"

"""Login Analysis audit bot.

Run with:  python bot.py
Reads data/ and regenerates FACTS.md (and its charts) from scratch every run.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write PNGs without needing a display
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FACTS = ROOT / "FACTS.md"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_data():
    """Load the login log (read compressed) and the employee list."""
    logins = pd.read_csv(DATA / "login_log.csv.gz", dtype=str, keep_default_na=False)
    employees = pd.read_csv(DATA / "employee_data.csv", dtype=str, keep_default_na=False)

    logins["LogEntry"] = logins["LogEntry"].astype(int)
    logins["Date"] = pd.to_datetime(logins["Date"], format="%Y-%m-%d")
    logins["Timestamp"] = logins["Date"] + pd.to_timedelta(logins["LoginTime"])

    # Employee dates are M/D/YYYY; blank EndDate means still employed.
    for col in ("StartDate", "EndDate"):
        employees[col] = pd.to_datetime(employees[col].replace("", None), format="%m/%d/%Y")

    return logins, employees


def part2_login_basics(logins, employees):
    """Part 2: totals, failure rate, day-of-week pattern, attempts per active day."""
    lines = ["## Part 2 — Login basics", ""]

    # a. Total login attempts (every row is one attempt, Admin included)
    total = len(logins)
    lines.append(f"**a. Total login attempts:** {total:,}")
    lines.append("")

    # b. Percentage of all attempts that failed
    failures = (logins["LoginSuccess"] == "Failure").sum()
    fail_pct = round(failures / total * 100, 2)
    lines.append(f"**b. Failed attempts:** {failures:,} of {total:,} = **{fail_pct:.2f}%**")
    lines.append("")

    # c. Attempts by day of week, Monday -> Sunday, plus a chart
    by_day = logins["Date"].dt.day_name().value_counts().reindex(WEEKDAYS, fill_value=0)
    lines.append("**c. Login attempts by day of week:**")
    lines.append("")
    lines.append("| Day | Attempts | Share |")
    lines.append("|---|---:|---:|")
    for day, n in by_day.items():
        lines.append(f"| {day} | {n:,} | {n / total * 100:.2f}% |")
    lines.append("")

    chart_name = "chart_logins_by_weekday.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(by_day.index, by_day.values, color="#4C72B0")
    ax.set_title("Login attempts by day of week (May 1 – Nov 30, 2022)")
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    for i, n in enumerate(by_day.values):
        ax.text(i, n, f"{n:,}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(ROOT / chart_name, dpi=120)
    plt.close(fig)
    lines.append(f"![Login attempts by day of week]({chart_name})")
    lines.append("")

    # d. Average attempts per employee per day they were actually active.
    #    Employees only (usernames in employee_data.csv), so Admin is excluded.
    #    An active day = a (user, date) with at least one attempt, success or failure.
    emp = logins[logins["UserName"].isin(employees["UserName"])]
    active_days = emp[["UserName", "Date"]].drop_duplicates().shape[0]
    per_active_day = round(len(emp) / active_days, 2)
    excluded = total - len(emp)
    lines.append(
        f"**d. Average login attempts per employee per active day:** **{per_active_day:.2f}**  "
    )
    lines.append(
        f"({len(emp):,} employee attempts ÷ {active_days:,} employee-days with at least one "
        f"attempt. {excluded:,} attempts by usernames not in employee_data.csv, i.e. Admin, "
        f"are excluded.)"
    )
    lines.append("")

    return lines


def md_table(df, floatfmt="{:,.2f}"):
    """Render a DataFrame as a GitHub markdown table."""
    def fmt(v):
        if isinstance(v, pd.Timestamp):
            return v.strftime("%Y-%m-%d")
        if isinstance(v, float):
            return "" if pd.isna(v) else floatfmt.format(v)
        if isinstance(v, (int, np.integer)):
            return f"{v:,}"
        return "" if v is None or (not isinstance(v, str) and pd.isna(v)) else str(v)

    cols = list(df.columns)
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in df.itertuples(index=False):
        out.append("| " + " | ".join(fmt(v) for v in row) + " |")
    return out


def employee_names(employees):
    return employees["FirstName"] + " " + employees["LastName"]


def part3_employee_analysis(logins, employees):
    """Part 3: per-employee counts, failure rates, post-termination, inactive, non-employees.

    Null is not zero: an employee with no log rows really has 0 logins (a count), but a blank
    EndDate means "still employed" (not a date), a user with no attempts has no failure rate,
    and an employee who never logged in has no LastLoginDate (left out, not treated as day 0).
    """
    lines = ["## Part 3 — Employee analysis", ""]
    emp = employees.copy()
    emp["EmployeeName"] = employee_names(emp)

    # 1. Every employee's successful / failed logins (left join from the employee file; 0 if none)
    counts = (
        logins.groupby(["UserName", "LoginSuccess"]).size().unstack(fill_value=0)
        .reindex(columns=["Success", "Failure"], fill_value=0)
    )
    el = emp[["UserName", "EmployeeName"]].merge(counts, on="UserName", how="left")
    el["SuccessfulLogins"] = el["Success"].fillna(0).astype(int)  # no rows -> genuinely 0 logins
    el["FailedLogins"] = el["Failure"].fillna(0).astype(int)
    el = el[["UserName", "EmployeeName", "SuccessfulLogins", "FailedLogins"]]
    el = el.sort_values(["SuccessfulLogins", "UserName"], ascending=[False, True])
    el.to_csv(ROOT / "employee_logins.csv", index=False)
    no_logins = ((el["SuccessfulLogins"] == 0) & (el["FailedLogins"] == 0)).sum()
    lines += [
        "### Logins per employee",
        "",
        f"`employee_logins.csv`: **{len(el):,} rows** (one per employee in employee_data.csv); "
        f"{no_logins:,} employees have no login attempts at all in the log (shown as 0 / 0).",
        "",
        "Top 10 by successful logins:",
        "",
        *md_table(el.head(10)),
        "",
    ]

    # 2. Failure rate for every username in the log (employee or not)
    fr = logins.groupby("UserName")["LoginSuccess"].agg(
        TotalAttempts="size", FailedAttempts=lambda s: (s == "Failure").sum()
    ).reset_index()
    fr["FailureRate"] = fr["FailedAttempts"] / fr["TotalAttempts"]
    fr["InEmployeeFile"] = fr["UserName"].isin(emp["UserName"]).map({True: "Yes", False: "No"})
    fr = fr.sort_values(["FailureRate", "TotalAttempts"], ascending=[False, False])
    top = fr.head(15).copy()
    top_show = top.copy()
    top_show["FailureRate"] = (top_show["FailureRate"] * 100).map("{:.2f}%".format)
    lines += [
        "### Failure rate by username (top 15)",
        "",
        f"All {len(fr):,} usernames that appear in the log, employee or not. "
        "Failure rate = failed ÷ total attempts.",
        "",
        *md_table(top_show),
        "",
    ]
    chart = "chart_failure_rate_top15.png"
    fig, ax = plt.subplots(figsize=(8, 6))
    t = top.iloc[::-1]
    colors = ["#C44E52" if v == "No" else "#4C72B0" for v in t["InEmployeeFile"]]
    ax.barh(t["UserName"], t["FailureRate"] * 100, color=colors)
    for i, (r, n) in enumerate(zip(t["FailureRate"], t["TotalAttempts"])):
        ax.text(r * 100 + 0.5, i, f"{r * 100:.1f}%  ({n:,} attempts)", va="center", fontsize=8)
    ax.set_xlim(0, 125)
    ax.set_xlabel("Failure rate (%)")
    ax.set_title("Top 15 usernames by login failure rate\n(red = not in employee file)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart, dpi=120)
    plt.close(fig)
    lines += [f"![Top 15 usernames by failure rate]({chart})", ""]

    # 3. Logins one or more days after the employee's EndDate
    m = logins.merge(emp[["UserName", "EmployeeName", "EndDate"]], on="UserName", how="inner")
    post = m[m["EndDate"].notna() & (m["Date"] >= m["EndDate"] + pd.Timedelta(days=1))]
    post = post.sort_values("LogEntry")
    post_out = pd.DataFrame({
        "LogEntry": post["LogEntry"],
        "EmployeeName": post["EmployeeName"],
        "EndDate": post["EndDate"].dt.strftime("%Y-%m-%d"),
        "LoginDate": post["Date"].dt.strftime("%Y-%m-%d"),
        "LoginSuccess": post["LoginSuccess"],
    })
    post_out.to_csv(ROOT / "post_termination_logins.csv", index=False)
    per = post.groupby(["UserName", "EmployeeName"]).agg(
        EndDate=("EndDate", "first"),
        FirstLogin=("Date", "min"),
        LastLogin=("Date", "max"),
        Attempts=("LogEntry", "size"),
        Successful=("LoginSuccess", lambda s: int((s == "Success").sum())),
    ).reset_index().sort_values("Attempts", ascending=False)
    lines += [
        "### Logins after termination (login date ≥ EndDate + 1 day)",
        "",
        f"**{len(post):,} logins** by **{post['UserName'].nunique()} employees**. "
        "Full list (LogEntry, EmployeeName, EndDate, LoginDate, LoginSuccess; by LogEntry) "
        "in `post_termination_logins.csv`.",
        "",
        *md_table(per),
        "",
        "First 10 rows of the full list:",
        "",
        *md_table(post_out.head(10)),
        "",
    ]

    # 4. Not terminated, at least one login, 30+ days since last login as of 2022-12-01
    as_of = pd.Timestamp("2022-12-01")
    active_emp = emp[emp["EndDate"].isna()]
    last = logins.groupby("UserName")["Date"].max().rename("LastLoginDate")
    ina = active_emp.merge(last, on="UserName", how="inner")  # inner: must have >= 1 login
    ina["TimeToLogin"] = (as_of - ina["LastLoginDate"]).dt.days
    ina = ina[ina["TimeToLogin"] >= 30][["UserName", "LastLoginDate", "TimeToLogin"]]
    ina = ina.sort_values("TimeToLogin", ascending=False)
    lines += [
        "### Inactive accounts (not terminated, ≥1 login, last login ≥30 days before 2022-12-01)",
        "",
        f"**{len(ina)} employees.**",
        "",
        *(md_table(ina) if len(ina) else ["(none)"]),
        "",
    ]

    # 5. Attempts whose username is not in the employee file
    non = logins[~logins["UserName"].isin(emp["UserName"])]
    ok = int((non["LoginSuccess"] == "Success").sum())
    bad = int((non["LoginSuccess"] == "Failure").sum())
    by_country = (
        non[non["LoginSuccess"] == "Failure"]["Country"].value_counts()
        .rename_axis("Country").reset_index(name="FailedAttempts")
    )
    lines += [
        "### Attempts by usernames not in the employee file",
        "",
        f"**{len(non):,} attempts** from {non['UserName'].nunique()} username(s) "
        f"({', '.join(sorted(non['UserName'].unique()))}): **{ok:,} succeeded, {bad:,} failed.**",
        "",
        "Failures by country:",
        "",
        *md_table(by_country),
        "",
    ]
    return lines


def part4_data_integrity(logins, employees):
    """Part 4: missing LogEntry numbers, plus evidence tables for who may have deleted them."""
    lines = ["## Part 4 — Data integrity", ""]
    ids = logins["LogEntry"].sort_values().to_numpy()
    full = np.arange(ids.min(), ids.max() + 1)
    missing = np.setdiff1d(full, ids)
    pd.DataFrame({"MissingLogEntry": missing}).to_csv(ROOT / "missing_log_entries.csv", index=False)

    # One row per gap: the surviving entries on either side of each run of missing numbers
    srt = logins.sort_values("LogEntry").reset_index(drop=True)
    step = srt["LogEntry"].diff()
    gi = srt.index[step > 1]
    gaps = pd.DataFrame({
        "BeforeEntry": srt.loc[gi - 1, "LogEntry"].to_numpy(),
        "AfterEntry": srt.loc[gi, "LogEntry"].to_numpy(),
        "Missing": (step[gi] - 1).astype(int).to_numpy(),
        "BeforeTime": srt.loc[gi - 1, "Timestamp"].to_numpy(),
        "AfterTime": srt.loc[gi, "Timestamp"].to_numpy(),
    })
    gaps["Date"] = pd.to_datetime(gaps["BeforeTime"]).dt.normalize()
    by_date = gaps.groupby("Date").agg(Gaps=("Missing", "size"), MissingEntries=("Missing", "sum")).reset_index()
    by_date["Weekday"] = by_date["Date"].dt.day_name()
    lines += [
        f"**{len(missing):,} LogEntry numbers are missing** between {ids.min():,} and {ids.max():,} "
        f"(in {len(gaps)} separate gaps). Full list in `missing_log_entries.csv`.",
        "",
        "Where the gaps fall:",
        "",
        *md_table(by_date[["Date", "Weekday", "Gaps", "MissingEntries"]]),
        "",
        "### Evidence for who may have deleted them",
        "",
    ]

    # Evidence A: users who logged in within 30 minutes before / during each gap
    ts = srt["Timestamp"].to_numpy()
    near = {}
    for b, a in zip(gaps["BeforeTime"], gaps["AfterTime"]):
        lo = np.searchsorted(ts, np.datetime64(b) - np.timedelta64(30, "m"), side="left")
        hi = np.searchsorted(ts, np.datetime64(a), side="right")
        for u in set(srt["UserName"].iloc[lo:hi]):
            near[u] = near.get(u, 0) + 1
    near_df = pd.DataFrame(sorted(near.items(), key=lambda x: -x[1]), columns=["UserName", "GapsNear"])
    totals = logins["UserName"].value_counts()
    near_df["TotalAttempts"] = near_df["UserName"].map(totals)
    lines += [
        f"**A. Users with a login within 30 minutes before (or during) a gap**, out of {len(gaps)} gaps "
        "(heavy users naturally appear often, so compare with TotalAttempts):",
        "",
        *md_table(near_df.head(10)),
        "",
    ]

    # Evidence B: activity on gap days vs other days (attempts per day, ratio)
    gap_days = set(gaps["Date"])
    on = logins[logins["Date"].isin(gap_days)]
    off = logins[~logins["Date"].isin(gap_days)]
    rate = pd.DataFrame({
        "PerGapDay": on["UserName"].value_counts() / on["Date"].nunique(),
        "PerOtherDay": off["UserName"].value_counts() / off["Date"].nunique(),
    }).fillna(0)
    rate = rate[rate["PerGapDay"] >= 5]
    rate["Ratio"] = rate["PerGapDay"] / rate["PerOtherDay"].where(rate["PerOtherDay"] > 0)
    rate = rate.sort_values("Ratio", ascending=False).head(10).rename_axis("UserName").reset_index()
    lines += [
        "**B. Users whose activity rises most on gap days** "
        "(attempts per day on gap days vs. other days; users with ≥5/day on gap days):",
        "",
        *md_table(rate),
        "",
    ]

    # Evidence C: people logging in after termination — were they active on gap days?
    emp = employees.copy()
    m = logins.merge(emp[["UserName", "EndDate"]], on="UserName", how="inner")
    post = m[m["EndDate"].notna() & (m["Date"] >= m["EndDate"] + pd.Timedelta(days=1))]
    pc = post.groupby("UserName").agg(
        EndDate=("EndDate", "first"),
        PostTermDays=("Date", "nunique"),
        GapDaysActive=("Date", lambda s: len(set(s) & gap_days)),
    ).reset_index().sort_values("GapDaysActive", ascending=False)
    lines += [
        f"**C. Employees logging in after termination: how many of the {len(gap_days)} gap days "
        "they were active on (post-termination logins only):**",
        "",
        *md_table(pc),
        "",
    ]
    return lines


HOLIDAYS = {
    "Memorial Day": "2022-05-30",
    "Independence Day": "2022-07-04",
    "Labor Day": "2022-09-05",
    "Thanksgiving": "2022-11-24",
}


def part5_holidays(logins, employees):
    """Part 5: holiday attempts vs. the average of the same weekday (holidays excluded)."""
    lines = ["## Part 5 — Holidays", ""]
    daily = logins.groupby("Date").size()
    hdates = [pd.Timestamp(d) for d in HOLIDAYS.values()]
    rows = []
    for name, d in HOLIDAYS.items():
        d = pd.Timestamp(d)
        same = daily[(daily.index.dayofweek == d.dayofweek) & (~daily.index.isin(hdates))]
        day = logins[logins["Date"] == d]
        actual = len(day)
        top_user = day["UserName"].value_counts()
        top_cty = day["Country"].value_counts()
        rows.append({
            "Holiday": name,
            "Date": d.strftime("%Y-%m-%d"),
            "Weekday": d.day_name(),
            "ActualAttempts": actual,
            "Baseline_SameWeekdayAvg": round(same.mean(), 1),
            "BaselineDays": len(same),
            "ActualPctOfBaseline": round(actual / same.mean() * 100, 1),
            "FailureRatePct": round((day["LoginSuccess"] == "Failure").mean() * 100, 1),
            "DistinctUsers": day["UserName"].nunique(),
            "TopUser": top_user.index[0],
            "TopUserAttempts": int(top_user.iloc[0]),
            "TopUserSharePct": round(top_user.iloc[0] / actual * 100, 1),
            "NonUSAttempts": int((day["Country"] != "United States").sum()),
            "TopCountry": top_cty.index[0],
            "TopCountryAttempts": int(top_cty.iloc[0]),
            "AttemptsExclTopUser": actual - int(top_user.iloc[0]),
        })
    hs = pd.DataFrame(rows)
    hs.to_csv(ROOT / "holiday_summary.csv", index=False)
    lines += [
        "**Expectation (baseline):** with the company closed, each holiday should see far fewer "
        "attempts than a normal working day of the same weekday. Baseline = average attempts on "
        "all other days with the same weekday in May–Nov 2022 (the four holidays excluded). "
        "Saved to `holiday_summary.csv`.",
        "",
        *md_table(hs[["Holiday", "Date", "Weekday", "ActualAttempts", "Baseline_SameWeekdayAvg",
                      "ActualPctOfBaseline", "FailureRatePct", "DistinctUsers"]], floatfmt="{:,.1f}"),
        "",
        "Breakdown by top user and country:",
        "",
        *md_table(hs[["Holiday", "TopUser", "TopUserAttempts", "TopUserSharePct", "NonUSAttempts",
                      "TopCountry", "TopCountryAttempts", "AttemptsExclTopUser"]], floatfmt="{:,.1f}"),
        "",
    ]
    chart = "chart_holidays_vs_baseline.png"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    x = np.arange(len(hs))
    ax.bar(x - 0.2, hs["Baseline_SameWeekdayAvg"], 0.4, label="Baseline (same-weekday avg)", color="#9DB4D3")
    ax.bar(x + 0.2, hs["ActualAttempts"], 0.4, label="Actual on holiday", color="#C44E52")
    for i, (b, a) in enumerate(zip(hs["Baseline_SameWeekdayAvg"], hs["ActualAttempts"])):
        ax.text(i - 0.2, b, f"{b:,.0f}", ha="center", va="bottom", fontsize=8)
        ax.text(i + 0.2, a, f"{a:,}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x, [f"{h}\n{d}" for h, d in zip(hs["Holiday"], hs["Date"])])
    ax.set_ylabel("Login attempts")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.set_title("Holiday login attempts vs. same-weekday baseline")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart, dpi=120)
    plt.close(fig)
    lines += [f"![Holiday attempts vs baseline]({chart})", ""]
    return lines


MIN_MILES = 100   # ignore small moves (imprecise IP geolocation, same metro area)
MAX_MPH = 100     # faster than anyone could drive between the two logins


def haversine_miles(lat1, lon1, lat2, lon2):
    """Great-circle distance in miles between two lat/long points (haversine formula)."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * 3958.8 * np.arcsin(np.sqrt(a))


def part6_travel(logins, employees):
    """Part 6: consecutive U.S. logins per user that are too far apart for the time between them."""
    lines = ["## Part 6 — Travel distance", ""]
    us = logins[logins["Country"] == "United States"].copy()
    us["Latitude"] = us["Latitude"].astype(float)
    us["Longitude"] = us["Longitude"].astype(float)
    # Order by actual time (LogEntry is not always chronological), LogEntry breaks ties
    us = us.sort_values(["UserName", "Timestamp", "LogEntry"])
    prev = us.groupby("UserName")[["LogEntry", "Timestamp", "State", "Latitude", "Longitude"]].shift(1)
    pairs = pd.DataFrame({
        "UserName": us["UserName"],
        "PrevLogEntry": prev["LogEntry"],
        "PrevTime": prev["Timestamp"],
        "PrevState": prev["State"],
        "PrevLat": prev["Latitude"],
        "PrevLon": prev["Longitude"],
        "LogEntry": us["LogEntry"],
        "Time": us["Timestamp"],
        "State": us["State"],
        "Lat": us["Latitude"],
        "Lon": us["Longitude"],
    }).dropna(subset=["PrevLogEntry"])
    pairs["PrevLogEntry"] = pairs["PrevLogEntry"].astype(int)
    pairs["Miles"] = haversine_miles(pairs["PrevLat"], pairs["PrevLon"], pairs["Lat"], pairs["Lon"]).round(1)
    pairs["Hours"] = ((pairs["Time"] - pairs["PrevTime"]).dt.total_seconds() / 3600).round(2)
    pairs["MPH"] = (pairs["Miles"] / pairs["Hours"].where(pairs["Hours"] > 0)).round(1)
    pairs["SameDay"] = (pairs["Time"].dt.normalize() == pairs["PrevTime"].dt.normalize()).map({True: "Yes", False: "No"})

    far = pairs[pairs["Miles"] > MIN_MILES]
    flag = far[(far["MPH"] > MAX_MPH) | (far["Hours"] <= 0)].sort_values(["UserName", "Time"])
    out = flag.copy()
    out["PrevTime"] = out["PrevTime"].dt.strftime("%Y-%m-%d %H:%M:%S")
    out["Time"] = out["Time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    out.to_csv(ROOT / "distance_flags.csv", index=False)
    same_day = int((flag["SameDay"] == "Yes").sum())
    per_user = flag.groupby("UserName").agg(
        Pairs=("LogEntry", "size"), States=("State", lambda s: ", ".join(sorted(set(s) | set(flag.loc[s.index, "PrevState"])))),
        MedianMiles=("Miles", "median"), MedianHours=("Hours", "median"), MaxMPH=("MPH", "max"),
    ).reset_index().sort_values("Pairs", ascending=False)
    lines += [
        f"**Rule:** for each user's consecutive U.S. logins (ordered by time), flag the pair if the two "
        f"locations are more than **{MIN_MILES} miles** apart (haversine distance) **and** the implied "
        f"speed is over **{MAX_MPH} mph** — faster than anyone could drive, so it needs a flight, a VPN, "
        f"or someone else using the account. The {MIN_MILES}-mile floor ignores imprecise IP geolocation.",
        "",
        f"U.S. consecutive pairs checked: {len(pairs):,}; pairs over {MIN_MILES} miles apart: {len(far):,}.",
        "",
        f"**Flagged pairs: {len(flag)}**, of which **{same_day} are on the same day.** "
        "Full list in `distance_flags.csv`.",
        "",
        *md_table(per_user, floatfmt="{:,.1f}"),
        "",
    ]
    chart = "chart_travel_pairs.png"
    fig, ax = plt.subplots(figsize=(8, 5))
    ok = far[~far.index.isin(flag.index)]
    ax.scatter(ok["Hours"], ok["Miles"], s=10, color="#9DB4D3", label=f"Not flagged (> {MIN_MILES} mi)")
    ax.scatter(flag["Hours"], flag["Miles"], s=22, color="#C44E52", label=f"Flagged (> {MAX_MPH} mph)")
    hx = np.geomspace(1, far["Hours"].max(), 200)
    ax.plot(hx, hx * MAX_MPH, color="#555", lw=1, ls="--", label=f"{MAX_MPH} mph line")
    ax.set_xscale("log")
    ax.set_ylim(0, far["Miles"].max() * 1.1)
    ax.set_xlabel("Hours since the user's previous U.S. login (log scale)")
    ax.set_ylabel("Miles from previous login")
    ax.set_title("Consecutive U.S. logins more than 100 miles apart")
    ax.legend(frameon=False, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart, dpi=120)
    plt.close(fig)
    lines += [f"![Distance vs time between consecutive logins]({chart})", ""]
    return lines


STREAK_FLAG = 10  # a success right after this many consecutive failures looks like a guessed password


def part7_failure_streaks(logins, employees):
    """Part 7: successful logins that come right after a long run of failures by the same user."""
    lines = ["## Part 7 — Our own check: success after a long failure streak", ""]
    # Time order per user (LogEntry is not always chronological); LogEntry breaks ties
    df = logins.sort_values(["UserName", "Timestamp", "LogEntry"]).reset_index(drop=True)
    fail = df["LoginSuccess"].eq("Failure")
    run_id = (~fail).groupby(df["UserName"]).cumsum()          # new run starts after each success
    streak = fail.groupby([df["UserName"], run_id]).cumsum()   # running count of failures in a row
    df["FailsBefore"] = streak.groupby(df["UserName"]).shift(1).fillna(0).astype(int)

    succ = df[~fail]  # every success, with the failures-in-a-row immediately before it
    dist = succ["FailsBefore"].value_counts().sort_index()
    total_succ = len(succ)

    flagged = succ[succ["FailsBefore"] >= STREAK_FLAG].copy()
    rows = []
    for i, r in flagged.iterrows():
        run = df.loc[i - r["FailsBefore"]: i - 1]  # the failed attempts in the streak
        rows.append({
            "UserName": r["UserName"],
            "SuccessLogEntry": r["LogEntry"],
            "SuccessTime": r["Timestamp"].strftime("%Y-%m-%d %H:%M:%S"),
            "FailuresBefore": r["FailsBefore"],
            "StreakStart": run["Timestamp"].min().strftime("%Y-%m-%d %H:%M:%S"),
            "StreakMinutes": round((r["Timestamp"] - run["Timestamp"].min()).total_seconds() / 60, 1),
            "FailureIPs": run["IPAddress"].nunique(),
            "SuccessIPSeenInStreak": "Yes" if r["IPAddress"] in set(run["IPAddress"]) else "No",
            "SuccessLocation": f"{r['State']}, {r['Country']}",
            "FailureCountries": ", ".join(sorted(run["Country"].unique())),
        })
    fl = pd.DataFrame(rows).sort_values(["FailuresBefore", "UserName"], ascending=[False, True])
    fl.to_csv(ROOT / "failure_streaks.csv", index=False)

    upto2 = dist[dist.index <= 2].sum()
    longest = df.assign(S=streak).groupby("UserName")["S"].max()
    lines += [
        f"**What we checked:** for each user, in time order, how many failed attempts came in a row "
        f"right before every successful login. A success after **{STREAK_FLAG}+ failures in a row** is "
        "flagged as a possible guessed password.",
        "",
        f"**Normal:** of {total_succ:,} successful logins, {upto2 / total_succ * 100:.2f}% came after 0–2 "
        f"failures in a row. Median longest failure streak per user: {longest.median():.0f}; "
        f"users whose longest streak is {STREAK_FLAG}+: {(longest >= STREAK_FLAG).sum()} "
        "(including Admin and EJeanneau51, whose long streaks are covered in Parts 3 and 5).",
        "",
        f"**Flagged: {len(fl)} successes by {fl['UserName'].nunique()} users** came right after "
        f"{STREAK_FLAG}+ failures. Saved to `failure_streaks.csv`.",
        "",
        *md_table(fl, floatfmt="{:,.1f}"),
        "",
    ]

    chart = "chart_failure_streaks.png"
    cap = 16
    d = dist.copy()
    d.index = [min(k, cap) for k in d.index]
    d = d.groupby(level=0).sum().reindex(range(cap + 1), fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#C44E52" if k >= STREAK_FLAG else "#4C72B0" for k in d.index]
    nz = d > 0  # log scale can't draw zero bars; empty bins are simply left blank
    ax.bar(d.index[nz], d.values[nz], color=[c for c, keep in zip(colors, nz) if keep])
    ax.set_yscale("log")
    ax.set_ylim(0.7, d.max() * 3)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
    for k, v in d.items():
        if v:
            ax.text(k, v, f"{v:,}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(range(cap + 1), [str(k) if k < cap else f"{cap}+" for k in range(cap + 1)])
    ax.set_xlabel("Failed attempts in a row immediately before the success")
    ax.set_ylabel("Successful logins (log scale)")
    ax.set_title(f"What normal looks like: failures before each successful login\n(red = {STREAK_FLAG}+ failures, flagged)")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / chart, dpi=120)
    plt.close(fig)
    lines += [f"![Failures in a row before each successful login]({chart})", ""]
    return lines


def write_facts(sections):
    """Rebuild FACTS.md from scratch. Never hand-edit FACTS.md."""
    header = [
        "# FACTS",
        "",
        f"**Course/NetID:** {COURSE}, {NETID}",
        "",
        "_Generated by `bot.py` — do not edit by hand; rerun `python bot.py` instead._",
        "",
    ]
    body = [line for section in sections for line in section]
    FACTS.write_text("\n".join(header + body) + "\n", encoding="utf-8")


def main():
    logins, employees = load_data()
    sections = [
        part2_login_basics(logins, employees),
        part3_employee_analysis(logins, employees),
        part4_data_integrity(logins, employees),
        part5_holidays(logins, employees),
        part6_travel(logins, employees),
        part7_failure_streaks(logins, employees),
    ]
    write_facts(sections)
    print(f"Wrote {FACTS.name}")


if __name__ == "__main__":
    main()
