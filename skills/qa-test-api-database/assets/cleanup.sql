-- qa-skills cleanup 2.11.0
-- Cleanup for <case IDs>. Run by the tester on a test database, never by the agent.
BEGIN;
-- Look first: SELECT COUNT(*) FROM <table> WHERE <key of rows this run created> = :key;
DELETE FROM <table> WHERE <key of rows this run created> = :key;
-- Children before parents. COMMIT only if the count matches what was created.
COMMIT;
