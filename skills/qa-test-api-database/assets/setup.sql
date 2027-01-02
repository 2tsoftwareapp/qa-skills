-- qa-skills setup 2.11.0
-- Setup for <case IDs>. Run by the tester on a test database, never by the agent.
-- Parameters: <name and meaning of each placeholder>
BEGIN;
INSERT INTO <table> (<columns>) VALUES (:value1, :value2);
-- Check the affected row count before COMMIT.
COMMIT;
