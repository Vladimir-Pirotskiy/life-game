//! Everything the screens show, computed from per-day totals of the player's entries.

use std::collections::BTreeMap;

use chrono::{Datelike, Days, NaiveDate};

use super::{Sphere, XP_DAY_QUEST, XP_JOB_QUEST};

/// Entries of one day with the same action and sphere, summed by the database.
#[derive(Debug, Clone)]
pub struct Agg {
    pub day: NaiveDate,
    pub action: String,
    pub sphere: Option<Sphere>,
    pub count: i64,
    pub xp: i64,
}

/// One day of the player's life.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Day {
    /// XP gained per sphere, in `Sphere::ALL` order.
    pub xp: [i64; 5],
    /// XP lost per sphere to things that harmed the player, as positive numbers.
    pub minus: [i64; 5],
    pub entries: i64,
    pub rope: bool,
    pub med: bool,
    pub cv: i64,
    pub apply: i64,
    pub prep: i64,
    pub net: i64,
}

impl Day {
    /// What each sphere got today, minuses taken off; may be below zero.
    pub fn sphere_xp(&self) -> [i64; 5] {
        std::array::from_fn(|i| self.xp[i] - self.minus[i])
    }

    /// XP of the entries, without quest bonuses. A minus eats only into this day: never below zero.
    pub fn entry_xp(&self) -> i64 {
        (self.xp.iter().sum::<i64>() - self.minus.iter().sum::<i64>()).max(0)
    }

    pub fn minus_total(&self) -> i64 {
        self.minus.iter().sum()
    }

    /// How many of the five spheres got something, minuses taken off.
    pub fn spheres(&self) -> usize {
        self.sphere_xp().iter().filter(|xp| **xp > 0).count()
    }

    pub fn full(&self) -> bool {
        self.spheres() == 5
    }

    pub fn quest_done(&self) -> bool {
        self.rope && self.med
    }

    /// XP of the day with the day-quest bonus.
    pub fn total(&self) -> i64 {
        self.entry_xp() + if self.quest_done() { XP_DAY_QUEST } else { 0 }
    }
}

/// The weekly job-search quest.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Job {
    pub cv: i64,
    pub apply: i64,
    pub prep: i64,
    pub net: i64,
}

impl Job {
    /// Applications needed for the second step.
    pub const APPLY_GOAL: i64 = 5;

    pub fn steps(&self) -> [bool; 4] {
        [self.cv > 0, self.apply >= Self::APPLY_GOAL, self.prep > 0, self.net > 0]
    }

    pub fn done_steps(&self) -> usize {
        self.steps().iter().filter(|done| **done).count()
    }

    pub fn done(&self) -> bool {
        self.done_steps() == 4
    }
}

/// Level `n` takes `n × 100` XP to pass, so every level is a bit longer than the last.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Level {
    pub level: i64,
    /// XP earned inside the current level.
    pub into: i64,
    /// XP the current level takes in full.
    pub need: i64,
}

impl Level {
    pub fn of(total_xp: i64) -> Level {
        let mut level = 1;
        let mut left = total_xp.max(0);
        while left >= level * 100 {
            left -= level * 100;
            level += 1;
        }
        Level { level, into: left, need: level * 100 }
    }

    pub fn to_next(&self) -> i64 {
        self.need - self.into
    }

    /// Progress through the level, 0–100.
    pub fn percent(&self) -> i64 {
        self.into * 100 / self.need
    }
}

/// Monday of the week `day` belongs to.
pub fn week_start(day: NaiveDate) -> NaiveDate {
    day - Days::new(u64::from(day.weekday().num_days_from_monday()))
}

#[derive(Debug, Clone, Default)]
pub struct Stats {
    days: BTreeMap<NaiveDate, Day>,
}

impl Stats {
    pub fn new(aggs: impl IntoIterator<Item = Agg>) -> Stats {
        let mut days: BTreeMap<NaiveDate, Day> = BTreeMap::new();
        for agg in aggs {
            let day = days.entry(agg.day).or_default();
            day.entries += agg.count;
            if let Some(sphere) = agg.sphere {
                if agg.xp < 0 {
                    day.minus[sphere.index()] -= agg.xp;
                } else {
                    day.xp[sphere.index()] += agg.xp;
                }
            }
            match agg.action.as_str() {
                "rope" => day.rope = true,
                "med" => day.med = true,
                "cv" => day.cv += agg.count,
                "apply" => day.apply += agg.count,
                "prep" => day.prep += agg.count,
                "net" => day.net += agg.count,
                _ => {}
            }
        }
        Stats { days }
    }

    pub fn is_empty(&self) -> bool {
        self.days.is_empty()
    }

    /// The day's totals; a day without entries is all zeroes.
    pub fn day(&self, day: NaiveDate) -> Day {
        self.days.get(&day).cloned().unwrap_or_default()
    }

    /// Job-search steps done in the week of `day`.
    pub fn job(&self, day: NaiveDate) -> Job {
        let start = week_start(day);
        let mut job = Job::default();
        for (_, d) in self.days.range(start..start + Days::new(7)) {
            job.cv += d.cv;
            job.apply += d.apply;
            job.prep += d.prep;
            job.net += d.net;
        }
        job
    }

    /// XP from the first day through `last`, with quest bonuses.
    fn xp_through(&self, last: NaiveDate) -> i64 {
        let mut xp = 0;
        let mut weeks = Vec::new();
        for (date, day) in self.days.range(..=last) {
            xp += day.total();
            let week = week_start(*date);
            if weeks.last() != Some(&week) {
                weeks.push(week);
            }
        }
        let job_weeks = weeks.into_iter().filter(|week| self.job(*week).done()).count();
        xp + job_weeks as i64 * XP_JOB_QUEST
    }

    pub fn total_xp(&self) -> i64 {
        self.days.keys().next_back().map_or(0, |last| self.xp_through(*last))
    }

    pub fn level(&self) -> Level {
        Level::of(self.total_xp())
    }

    /// XP earned in the week of `day`, with quest bonuses.
    pub fn week_xp(&self, day: NaiveDate) -> i64 {
        let start = week_start(day);
        let entries: i64 = self.days.range(start..start + Days::new(7)).map(|(_, d)| d.total()).sum();
        entries + if self.job(day).done() { XP_JOB_QUEST } else { 0 }
    }

    /// The last `n` days ending on `end`, oldest first.
    pub fn window(&self, end: NaiveDate, n: u64) -> Vec<(NaiveDate, Day)> {
        (0..n)
            .rev()
            .map(|back| {
                let date = end - Days::new(back);
                (date, self.day(date))
            })
            .collect()
    }

    /// How many of the last `n` days have at least one entry.
    pub fn active_days(&self, end: NaiveDate, n: u64) -> usize {
        self.window(end, n).iter().filter(|(_, day)| day.entries > 0).count()
    }

    /// XP per sphere over the last `n` days ending on `end`.
    pub fn sphere_xp(&self, end: NaiveDate, n: u64) -> [i64; 5] {
        let mut sum = [0; 5];
        for (_, day) in self.window(end, n) {
            for (i, xp) in day.xp.iter().enumerate() {
                sum[i] += xp;
            }
        }
        sum
    }

    /// In how many of the last `n` days each sphere got something.
    pub fn sphere_days(&self, end: NaiveDate, n: u64) -> [usize; 5] {
        let mut sum = [0; 5];
        for (_, day) in self.window(end, n) {
            for (i, xp) in day.xp.iter().enumerate() {
                if *xp > 0 {
                    sum[i] += 1;
                }
            }
        }
        sum
    }

    /// Days with all five spheres.
    pub fn full_days(&self) -> usize {
        self.days.values().filter(|day| day.full()).count()
    }

    /// The day with the most XP; the earliest one on a tie.
    pub fn best_day(&self) -> Option<(NaiveDate, i64)> {
        let mut best: Option<(NaiveDate, i64)> = None;
        for (date, day) in &self.days {
            let total = day.total();
            if total > 0 && best.is_none_or(|(_, xp)| total > xp) {
                best = Some((*date, total));
            }
        }
        best
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn d(day: u32) -> NaiveDate {
        // December 2026: the 1st is a Tuesday, the 7th a Monday.
        NaiveDate::from_ymd_opt(2026, 12, day).unwrap()
    }

    fn agg(day: u32, action: &str, sphere: Option<Sphere>, count: i64, xp: i64) -> Agg {
        Agg { day: d(day), action: action.into(), sphere, count, xp }
    }

    #[test]
    fn levels_get_longer() {
        assert_eq!(Level::of(0), Level { level: 1, into: 0, need: 100 });
        assert_eq!(Level::of(99).level, 1);
        assert_eq!(Level::of(100), Level { level: 2, into: 0, need: 200 });
        assert_eq!(Level::of(1910), Level { level: 6, into: 410, need: 600 });
        assert_eq!(Level::of(1910).to_next(), 190);
        assert_eq!(Level::of(-5).level, 1);
    }

    #[test]
    fn week_starts_on_monday() {
        assert_eq!(week_start(d(3)), NaiveDate::from_ymd_opt(2026, 11, 30).unwrap());
        assert_eq!(week_start(d(7)), d(7));
        assert_eq!(week_start(d(13)), d(7));
    }

    #[test]
    fn day_quest_needs_both_steps_on_one_day() {
        let split = Stats::new([
            agg(3, "rope", Some(Sphere::Health), 1, 30),
            agg(4, "med", Some(Sphere::Mind), 1, 20),
        ]);
        assert_eq!(split.total_xp(), 50);
        let together = Stats::new([
            agg(3, "rope", Some(Sphere::Health), 1, 30),
            agg(3, "med", Some(Sphere::Mind), 1, 20),
        ]);
        assert!(together.day(d(3)).quest_done());
        assert_eq!(together.total_xp(), 50 + XP_DAY_QUEST);
    }

    #[test]
    fn job_quest_counts_one_week_only() {
        let stats = Stats::new([
            agg(7, "cv", Some(Sphere::Work), 1, 20),
            agg(8, "apply", Some(Sphere::Work), 3, 30),
            agg(9, "apply", Some(Sphere::Work), 2, 20),
            agg(10, "prep", Some(Sphere::Growth), 1, 20),
            // The next week: does not help the first one.
            agg(14, "net", Some(Sphere::Work), 1, 10),
        ]);
        assert_eq!(stats.job(d(9)).steps(), [true, true, true, false]);
        assert!(!stats.job(d(9)).done());
        assert_eq!(stats.job(d(14)).steps(), [false, false, false, true]);
        assert_eq!(stats.total_xp(), 100);
    }

    #[test]
    fn finished_job_quest_pays_once() {
        let stats = Stats::new([
            agg(7, "cv", Some(Sphere::Work), 1, 20),
            agg(8, "apply", Some(Sphere::Work), 5, 50),
            agg(9, "prep", Some(Sphere::Growth), 1, 20),
            agg(10, "net", Some(Sphere::Work), 2, 20),
        ]);
        assert!(stats.job(d(11)).done());
        assert_eq!(stats.total_xp(), 110 + XP_JOB_QUEST);
        assert_eq!(stats.week_xp(d(13)), 110 + XP_JOB_QUEST);
        assert_eq!(stats.week_xp(d(14)), 0);
    }

    #[test]
    fn unassigned_entry_makes_the_day_active_without_xp() {
        let stats = Stats::new([agg(3, "other", None, 1, 0)]);
        assert_eq!(stats.active_days(d(3), 14), 1);
        assert_eq!(stats.total_xp(), 0);
        assert_eq!(stats.day(d(3)).spheres(), 0);
    }

    #[test]
    fn windows_and_sphere_sums() {
        let stats = Stats::new([
            agg(1, "rope", Some(Sphere::Health), 1, 30),
            agg(3, "rope", Some(Sphere::Health), 1, 30),
            agg(3, "learn", Some(Sphere::Growth), 2, 40),
        ]);
        let window = stats.window(d(3), 3);
        assert_eq!(window.iter().map(|(date, _)| *date).collect::<Vec<_>>(), [d(1), d(2), d(3)]);
        assert_eq!(stats.active_days(d(3), 3), 2);
        assert_eq!(stats.sphere_xp(d(3), 3), [60, 0, 0, 0, 40]);
        assert_eq!(stats.sphere_days(d(3), 3), [2, 0, 0, 0, 1]);
        assert_eq!(stats.sphere_xp(d(2), 1), [0; 5]);
    }

    #[test]
    fn full_and_best_days() {
        let stats = Stats::new([
            agg(2, "rope", Some(Sphere::Health), 1, 30),
            agg(2, "med", Some(Sphere::Mind), 1, 20),
            agg(2, "save", Some(Sphere::Money), 1, 20),
            agg(2, "work", Some(Sphere::Work), 1, 20),
            agg(2, "learn", Some(Sphere::Growth), 1, 20),
            agg(3, "work", Some(Sphere::Work), 1, 20),
        ]);
        assert_eq!(stats.full_days(), 1);
        assert_eq!(stats.best_day(), Some((d(2), 110 + XP_DAY_QUEST)));
        assert!(Stats::default().best_day().is_none());
    }

    #[test]
    fn a_minus_eats_only_into_its_own_day() {
        let stats = Stats::new([
            agg(1, "other", Some(Sphere::Mind), 1, 30),
            agg(2, "other", Some(Sphere::Mind), 1, 10),
            agg(2, "minus", Some(Sphere::Health), 4, -20),
        ]);
        let day = stats.day(d(2));
        assert_eq!(day.sphere_xp()[Sphere::Health.index()], -20);
        assert_eq!(day.minus_total(), 20);
        assert_eq!(day.entry_xp(), 0, "a day never ends below zero");
        assert_eq!(day.spheres(), 1);
        assert_eq!(stats.total_xp(), 30, "earlier days and levels are never touched");
    }

    #[test]
    fn a_small_minus_takes_off_part_of_the_day() {
        let stats = Stats::new([agg(1, "other", Some(Sphere::Mind), 2, 20), agg(1, "minus", Some(Sphere::Health), 1, -5)]);
        assert_eq!(stats.day(d(1)).entry_xp(), 15);
        assert_eq!(stats.total_xp(), 15);
    }

    #[test]
    fn a_minus_in_a_sphere_with_gains_leaves_it_counted_only_while_above_zero() {
        let stats = Stats::new([agg(1, "sport", Some(Sphere::Health), 1, 30), agg(1, "minus", Some(Sphere::Health), 1, -5)]);
        assert_eq!(stats.day(d(1)).sphere_xp()[Sphere::Health.index()], 25);
        assert_eq!(stats.day(d(1)).spheres(), 1);
    }
}
