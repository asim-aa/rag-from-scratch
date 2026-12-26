-- sampledata.sql
-- Responsibility: fill the tasks table with 10 fictional records.
-- Run schema.sql first.
--
-- Some tasks mean similar things but use different words. Later phases can
-- use them to test whether search finds meaning, not just matching words:
--   sign-in problems : 1, 2, 3
--   data protection  : 4, 5
--   new-hire guidance: 6, 7
--   slow performance : 8, 9
--   unrelated        : 10

INSERT INTO tasks (id, task_desc, assigned_to, status, due_date, created_date)
VALUES
    (1,  'Fix the bug that stops users from logging in after a password reset',
         'Priya Sharma',   'in_progress', '2027-01-08', '2026-12-01'),
    (2,  'Investigate why some customers cannot access their accounts',
         'Marcus Lee',     'pending',     '2027-01-12', '2026-12-03'),
    (3,  'Add two-factor authentication to the sign-in page',
         'Elena Garcia',   'pending',     '2027-02-15', '2026-12-05'),
    (4,  'Set up automatic nightly backups of the customer database',
         'David Okafor',   'completed',   '2026-12-15', '2026-11-20'),
    (5,  'Test that we can restore lost records from a saved copy',
         'Hannah Kim',     'blocked',     '2027-01-20', '2026-12-08'),
    (6,  'Write an onboarding guide for newly hired engineers',
         'Tom Becker',     'in_progress', '2027-01-15', '2026-12-10'),
    (7,  'Prepare first-week training materials for incoming staff',
         'Aisha Rahman',   'pending',     '2027-01-29', '2026-12-12'),
    (8,  'Reduce the loading time of the reports dashboard',
         'Lucas Martin',   'in_progress', '2027-01-22', '2026-12-14'),
    (9,  'Speed up the sluggish search results screen',
         'Mei Chen',       'completed',   '2026-12-18', '2026-11-25'),
    (10, 'Order replacement monitors for the design team',
         'Sofia Rossi',    'pending',     '2027-01-05', '2026-12-18');
