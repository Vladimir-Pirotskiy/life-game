-- A short name the agent gave an action that is not on the rule list ("Семья", "Сон").
alter table entries add column label text check (char_length(label) between 1 and 40);
