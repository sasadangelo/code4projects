---
layout: post
title: "Pheidippides: An AI Running Coach from 5K to Marathon"
seo_title: "Pheidippides: An AI Running Coach for Claude Code"
post_series_id: generative-and-agentic-ai
date: 2026-12-23
author: sasadangelo
medium: true
slug: pheidippides-ai-running-coach
image: /assets/img/pheidippides-ai-running-coach-hero.webp
excerpt: "Pheidippides is an AI running coach for Claude Code: it plans your season from 5K to marathon, reviews every run with Garmin data and puts recovery first."
categories:
  - "Artificial Intelligence"
---

![Pheidippides, the AI running coach: a Greek runner in a tunic and laurel wreath with a headset, running past a temple]({{ site.baseurl }}/assets/img/pheidippides-ai-running-coach-hero.webp){:width="760" height="400" .responsive_img}

## Introduction

A training app gives you a plan, but it does not know you. It does not know that you stop every November because of work, that your plantar fascia complains after a jump in volume, or that a bad night changes what today's session should be. A good coach knows all of this, and most amateur runners do not have one.

**Pheidippides** is an AI running coach for Claude Code, made for people who love running and racing, from the 5K to the marathon. It gets to know you, plans your season with you, reviews every run against your Garmin data and your own words, and keeps you healthy, because recovery comes before performance. It is free and open source: you can find it on the [Pheidippides website](https://sasadangelo.github.io/pheidippides/) and in its [GitHub repository](https://github.com/sasadangelo/pheidippides).

I built it for myself. I have been running since 2014 and I have never been fast. My training has always come in waves: injuries, two surgeries, a chronic Eustachian tube dysfunction and a stressful job have stopped me again and again. The most stable year, so to speak, was 2017, when I ran a 10K in about 53 minutes. It is not a great time, but it is the best I have ever done, and I never gave up. This year I started again in February, as usual, and the summer heat stopped me again, as it had many times before. In September I started over, this time with a structured program based on the ideas of [Jack Daniels](https://en.wikipedia.org/wiki/Jack_Daniels_(coach)), [Renato Canova](https://en.wikipedia.org/wiki/Renato_Canova) and [Orlando Pizzolato](https://en.wikipedia.org/wiki/Orlando_Pizzolato), and of other runners whose books and articles I have read, such as [Alberto Salazar](https://en.wikipedia.org/wiki/Alberto_Salazar), [Meb Keflezighi](https://en.wikipedia.org/wiki/Meb_Keflezighi) and [Fulvio Massini](https://fulviomassini.com/). Pheidippides is that program, turned into an agent.

This is the last article of the series *Generative & Agentic AI*: the [previous article]({{ site.baseurl }}/montaigne-ai-agent-blog-workflow/) presented Montaigne, the agent that runs this blog.

You should read this article if:

- you run races from the 5K to the marathon and want a coach that adapts to your life and your body;
- you have a Garmin watch and want your data to drive the plan, not just fill a chart;
- you are curious how a team of AI agents can follow one athlete for months without losing track.

## The AI Running Coach and Its Team

A real athlete has more than one coach: a running coach, a doctor, a strength coach, a nutritionist. Pheidippides works the same way, with a **running coach** at the center and three specialists it relies on: a small, everyday version of the [multi-agent systems where agents collaborate]({{ site.baseurl }}/understanding-a2a-the-protocol-for-agent-collaboration/).

![The running coach at the center talks to the athlete; around it, in their own context windows, the health coach, the strength coach and the platform sync, each returning a short reply]({{ site.baseurl }}/assets/img/pheidippides-ai-running-coach-team.svg){:width="760" height="420" loading="lazy" .responsive_img}
*The running coach talks to you; the specialists work in their own context and hand back a short reply*

| Coach | What it does |
| --- | --- |
| **Running coach** | Talks to you, plans the season and the training, reviews every run and every week, adapts the plan |
| **Health coach** | Reads resting heart rate, HRV and sleep as trends, follows every pain with a traffic light, coaches nutrition |
| **Strength coach** | Runs a monthly strength and mobility test, plans the strength sessions around the quality runs |
| **Platform sync** | Downloads runs and health data from Garmin Connect, computes the metrics, pushes the workouts to the watch |

The running coach is the only one that talks to you. When a request belongs to a specialist ("how did I sleep?", "my calf hurts", "sync the week"), the running coach hands it to a **subagent**. A common misconception is that a subagent is another program running beside the coach. It is not: the [Claude Code documentation](https://code.claude.com/docs/en/sub-agents) says that subagents work within a single session, each in its own context window. It is the same session that opens a fresh, empty context, does the task there, and brings back only a short summary.

Why does that matter? A Garmin sync reads hundreds of data points per run: laps, heart rate, power, weather. If all of that landed in the main conversation, it would fill the coach's [context window]({{ site.baseurl }}/how-a-chatbot-works/) with numbers it never needs again, and the coach would start to lose track of what matters: what you said, what was agreed last week, what comes next. The subagent keeps that processing out of the main window, the same way a coach reads the lab report and tells you only what it means for tomorrow.

> The subagent is a clean desk for a messy task: the work happens there, and only the result comes back.

## The Lifecycle of a Season

Everything Pheidippides does follows a cycle that starts with getting to know you and repeats every week, every training block and every season.

![The Pheidippides lifecycle: onboarding, season plan, training plan, then the weekly loop of session review, week review and the next week on the watch, with adapt and race branching off it, and a transition that leads to the next training plan]({{ site.baseurl }}/assets/img/pheidippides-ai-running-coach-lifecycle.svg){:width="760" height="520" loading="lazy" .responsive_img}
*Onboarding and the season plan happen once; the weekly loop runs until the next race and transition*

The planning works on four levels, from the longest to the shortest:

- **Season**: about a year, with 3-4 goal races, plus a long-term horizon of 2-3 years.
- **Macrocycle**: a block of 6-20 weeks that ends with one goal race.
- **Mesocycle**: about 4 weeks, usually 3 of load and 1 of recovery.
- **Week**: the sessions, pushed to the watch week by week.

Everything the coach learns is written to your own Git repository: a profile, a season plan, a training plan, a log page per week, a decision log. Nothing lives in the plugin. That is why the coach remembers: every decision rests on what you actually ran and on what was agreed before, never on a fresh guess.

### Onboarding

The first session builds your profile, one section at a time and one question at a time: personal data, devices, running history, goals, availability, health, strength and coaching preferences. It connects Garmin and syncs the last 3-4 weeks first, so the coach can start from your current load; older history follows a little at a time in later sessions, one year at a time.

The onboarding asks for **constraints, not wishes**: a wake-up time that cannot move, an office day, the maximum time you have on a weekday morning. A plan that does not fit your life is a plan you will drop. For me, the history was the most useful part: ten years of Garmin data showed that I had stopped for three weeks or more 22 times, and that November was my most dangerous month, because of work and darkness.

### Season Plan

With the profile in place, the coach agrees the season with you. First the **priority**, in your own words, which settles every later conflict (mine is "health first, performance second"). Then the long-term goals, each with an estimated probability, the goal races and the training races, the **risk windows** from your history (heat, work peaks, darkness) with a countermeasure for each, and the rules every plan will follow.

The goals are estimates, not promises. Every target comes with the reasoning behind it: the current VDOT, your age, your past results, the time you have. The coach proposes and argues; you decide.

### Training Plan

Only the next macrocycle is written in detail, during the transition before it, from the latest race or test. It splits into phases, each with its purpose:

- **base**: easy volume, tissue capacity (tendons, fascia, calves), strides;
- **development**: threshold first, then VO2max, while the long run grows;
- **specific**: the race's own demands, with work at race pace;
- **taper**: volume down, short intensity touches kept.

Paces come from Daniels' VDOT, from a race run all-out in the last weeks, never from the target time. Progression follows strict rules: one variable at a time, at most one "longest ever" a week, weekly volume up by 10% at most, and paces change only after a race or a test. Weeks far ahead stay as a sketch and become precise in the week review, with the latest data.

### Session Review

After every run, the coach syncs the data, finds the planned session and reads it against the right measure: heart rate for easy runs and long runs, pace and regularity for Tempo runs and reps. Then it asks you how it felt, one question at a time, and gives a short verdict: as expected, worse or better. One session alone is usually noise; pain, illness or an interrupted run are not.

### Week Review

At the end of the week the coach looks at the whole picture: sessions done, volume against the plan, load, recovery signals, the trend over the last weeks. It confirms next week, makes the sketched sessions precise, and, once you agree, pushes them to your Garmin calendar.

### Adapt

A plan is a forecast, and the body does not read it. When a review says the plan no longer fits, the coach changes it at the **smallest scope that solves the problem**: today's session before the week, the week before the mesocycle, the goal last. What was missed is never made up, and a session that went better than expected does not speed things up.

### Race

Around each race the coach checks the taper and agrees a strategy **within the work already tested**: no more distance at threshold in the race than you have run in training. It also predicts the race, in two ways. The VDOT tables give the equivalent time from your latest race, and a field test gives the pace for the day: for my next 10K I use Pizzolato's 7-minute test, the same one I used before my 2017 best, with the race pace set at the test pace plus 5%. After the race, the coach analyses it on the watch data and plans the recovery.

### Dashboard

After every review, the coach rebuilds a small website from your repository: the plan week by week, the results, the progress by session type, health and nutrition. It is a second channel to you, after the chat, with the same numbers and the same verdict. You can see a real one in the [dashboards of my own training](https://sasadangelo.github.io/pheidippides-athlete/).

## The Metrics

There is an old saying in management: what gets measured gets improved. It is true for running too, with one condition: the measure must say what you think it says.

### The Endurance Score

Take distance. Two runners both run 10 km on Sunday. The first runs it at a steady heart rate, without stopping. The second walks four times and finishes with a heart rate 15 beats higher than at the start. Same distance, very different endurance. This is why Pheidippides computes an **Endurance Score (ES)** for every long run:

```text
ES = (speed / average HR) × km × 100 × C × M_dec × H
```

- `speed / average HR`: the metres you cover per heartbeat, the efficiency of the run;
- `km`: the distance;
- `C`: continuity, which drops with every walk break;
- `M_dec`: the aerobic drift, which drops when the heart rate climbs at the same pace (decoupling above 5%);
- `H`: recency, which drops when you have not run a similar distance in the last two weeks.

My own long runs show what it measures. On 13 September 2026 I ran 4.2 km at 7:24/km without a stop: ES 6.2. On 29 November I ran 8.5 km at 6:56/km, average heart rate 150, decoupling 1.1%: ES 13.6. The distance doubled, but the score also says the run was continuous, efficient and stable.

### The Other Metrics

The other metrics follow the same idea: each one answers a precise question.

| Metric | The question it answers |
| --- | --- |
| **HR zones** (Karvonen) | How hard is easy for me today? Zones on the heart rate reserve, updated with the resting HR of the last 7 days |
| **Decoupling** | Does my heart rate drift up on the long run at the same pace? |
| **Endurance Score** | How much aerobic endurance do my long runs show? |
| **Capacity Score** | How long can I hold my threshold, in Tempo runs of 20 minutes or more and in races? |
| **Threshold pace** | What pace do I run at threshold HR, from Tempo runs and races? |
| **Estimated VO2max** | What does the HR/pace relationship of my runs say about my aerobic ceiling? |
| **Running economy** | Do I cover more ground per heartbeat, and per watt, at the same pace? |
| **CTL / ATL / TSB** | How much fitness, fatigue and freshness do I have, in the Banister model? |
| **Monthly profile** | How does every metric move month by month, as an index and a radar chart? |

The monthly profile puts them together. Every metric becomes an index, with 100 for its first month with data, so metrics in different units fit on one chart, and the shape of the chart shows what kind of runner you are becoming. Mine, from October to November 2026:

![A radar chart of eight runner qualities, October against November 2026: endurance grew from 143 to 194, strength from 100 to 143 and mobility from 100 to 112, while threshold pace, VO2max and the two economy indices stayed close to 100]({{ site.baseurl }}/assets/img/pheidippides-ai-running-coach-profile.svg){:width="760" height="600" loading="lazy" .responsive_img}
*My monthly runner profile: endurance and strength grew first, the rest moves more slowly*

Endurance grew the most, strength and mobility followed the monthly test, while threshold pace, VO2max and economy barely moved. That is what the metrics should do: endurance answers in weeks, the threshold in 4-6 weeks, VO2max in months.

Not every metric has the same role. **Decision metrics** (heart rate, decoupling, pains, sleep, resting HR, HRV, the regularity of the reps) drive the plan. **Lab metrics** (VO2max, economy, the scores, the load) are read as trends over 4-8 weeks, never as tomorrow's session. A wrist sensor and a formula have margins of error: the trend is information, a single value is noise.

## Garmin Support

Pheidippides reads its data from [Garmin Connect](https://connect.garmin.com), through the open-source [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) library. The scripts run with [uv](https://docs.astral.sh/uv/), which installs their dependencies on the first run. Your credentials stay in `.pheidippides/.env`, a file the onboarding creates and keeps out of Git, and that you fill in yourself:

```text
GARMIN_EMAIL=you@example.com
GARMIN_PASSWORD=your-password
```

The first login may ask for an MFA code in the terminal; after that a cached token is reused. You never paste the password into the chat.

Every sync, run by the platform-sync subagent, does the same steps:

1. **Activities**: every run of the missing weeks, with laps, pace, heart rate, running power, your RPE, your notes and the weather, written to `training-log/week-N.md`.
2. **Health**: resting heart rate, HRV and sleep for every day, written to `health-log/daily-health.md`.
3. **Zones**: the resting HR of the last 7 days updates the heart rate zones. The maximum HR changes only when you confirm it, never from a single spike.
4. **Metrics**: decoupling and Endurance Score on the long runs, Capacity Score on the Tempo runs, threshold pace, VO2max, running economy, the monthly profile.

The data also flow the other way. After the week review, the coach pushes the next week's workouts to the Garmin calendar, with pace ranges and notes, and the watch guides you through each session. The push runs as a dry-run first, and for real only when you agree. Without a Garmin, you can still write your runs in the log by hand or describe them in the chat.

## Recovery Comes First

Training does not make you fitter: the recovery after training does. A session is a stimulus; the adaptation happens while you rest. Most amateur runners, me included for years, train hard and recover badly, and then wonder why they get injured or stop. This is why recovery is the part of Pheidippides I care about most, and it works on every level of the plan.

### Recovery at Every Level

![Recovery at every level of the plan: transitions between macrocycles, deload weeks inside each mesocycle, rest days and easy runs inside the week, the cool-down at the end of each session, and the daily readiness check on resting HR, HRV and sleep]({{ site.baseurl }}/assets/img/pheidippides-ai-running-coach-recovery.svg){:width="760" height="440" loading="lazy" .responsive_img}
*From the season to the single morning, every level of the plan has its own recovery*

| Level | Recovery | What it is |
| --- | --- | --- |
| **Season** | Transition | 1 week after a 5K, 2 after a 10K that ends a season, 2-3 after a half marathon, about 3 at the end of the year |
| **Mesocycle** | Deload week | 3 weeks of load and 1 of recovery by default (2:1 or 1:1 when age or fatigue ask for it), with volume down by 25-30% |
| **Week** | Rest days and easy runs | With 3 runs a week, 4 days of rest; when a day is added, it is an easy run, and easy means easy |
| **Session** | Cool-down | Heart rate and blood pressure come down gradually: after 50, the most important reason to never stop dead after hard work |
| **Day** | Readiness check | Resting HR, HRV and sleep decide whether today's session runs as planned |

### The Morning Check

The last row of the table is the one that makes the difference. Every morning of a session, the coach looks at five signals: **resting heart rate** above its 7-day range, **HRV** below its range, **sleep** under 6 hours, pain at the first steps, and how you feel. The rule in my season plan is simple:

| Signals out of range | What happens today |
| --- | --- |
| **0** | The session as planned |
| **1** | The session, but lighter: fewer reps, or the slower half of the Tempo band |
| **2 or more**, pain or illness | An easy run of 20-30 minutes, or rest |

If the signals stay out of range for 3 days or more, or 2 sessions in a row have been adapted, the deload week comes forward and the rest of the plan slides by one week. One signal alone is noise; several signals for several days are a message.

The health coach reads these values as **trends**, never as a diagnosis. A night without the watch has no HRV and no real resting HR, so it is left out of the averages, and illness or medicine days are not read as training fatigue. For anything persistent or worrying, the health coach says one thing only: see a doctor.

## Getting Started

You need [Claude Code](https://claude.com/product/claude-code), a Git repository for your training data (a new, empty one is fine) and uv. A Garmin account is optional. Install the plugin:

```shell
claude plugin marketplace add sasadangelo/pheidippides
claude plugin install pheidippides@pheidippides
```

Then, in Claude Code, from your training repository:

```text
/pheidippides:running-coach let's start
```

The coach sets up the repository and starts the onboarding. When the profile is ready, ask it to plan the season, and it goes on from there. If you want to see what a repository looks like after a few months, mine is public: [pheidippides-athlete](https://github.com/sasadangelo/pheidippides-athlete), with its profile, season plan, weekly logs and metrics.

The [Pheidippides website](https://sasadangelo.github.io/pheidippides/) has the rest, and the [user guide](https://github.com/sasadangelo/pheidippides/blob/main/docs/guide.md) covers the settings, Garmin and the dashboards. The code is on [GitHub](https://github.com/sasadangelo/pheidippides) under the MIT license: issues, ideas and pull requests are welcome.

A last word of caution: Pheidippides is an AI tool, not a doctor and not a replacement for a human coach. Its estimates have margins of error, and symptoms such as chest pain, palpitations or dizziness must be checked by a professional.

## Conclusion

I have run for twelve years, and my problem was never the method or the talent: it was continuity. Every time I ran for a few months with some structure, I improved; every time work, heat or health got in the way, I stopped and started from zero. Pheidippides is the coach I needed: one that knows my history, plans around my life, reads my data every day and stops me before my body has to.

In this article we covered:

- why a training plan is not a coach, and why I built one for myself;
- the team of coaches, and why the specialists work in subagents with their own context;
- the lifecycle, from the onboarding and the season plan to the weekly reviews and the races;
- the metrics, and why the Endurance Score says more than the distance;
- how Pheidippides reads Garmin data and pushes workouts to the watch;
- recovery at every level, from the season transition to the morning check of resting HR, HRV and sleep.

This article closes the series *Generative & Agentic AI*, which I plan to collect into a book: from the history of AI to two agents I use every day, one for this blog and one for my running. If you race and wear a Garmin, try the onboarding, and let me know how it goes.

---

If you enjoyed this article, don't forget to **give it a clap 👏**, **share it with your friends 🔗**, and **follow me for more tips and tutorials on software development 📘**. Your support helps me create more content like this — thank you! 🙌

**Note**: English is not my native language, and this article was drafted with the assistance of AI. However, all the ideas, projects, concepts, and content are entirely my own.
