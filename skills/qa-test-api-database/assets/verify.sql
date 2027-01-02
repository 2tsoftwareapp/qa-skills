-- qa-skills verify 2.10.0
-- Verify <case ID>: <what must be true>. One read statement.
-- Put one placeholder of your database driver for each value (see SKILL.md). None in comments.
SELECT <columns that prove the rule> FROM <table> WHERE <unique key> = %s
