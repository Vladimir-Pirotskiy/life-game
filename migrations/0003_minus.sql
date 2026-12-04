-- Something that harmed the player ("slept little") costs a little XP: stored as a negative value.
-- The minus only eats into the XP of its own day, never into earlier days or levels (see stats.rs).
alter table entries drop constraint entries_xp_check;
alter table entries add constraint entries_xp_check check (xp between -100 and 1000);
