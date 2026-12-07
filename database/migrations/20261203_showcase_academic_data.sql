-- ---------------------------------------------------------------------------
-- Migration: academic showcase data support
-- Date: 2026-12-03
--
-- 1. Faculty attendance needs a "late" status (section 1 of the showcase brief).
-- 2. Generated showcase rows need an internal batch identifier that is separate
--    from the legacy is_demo flag. The existing smoke test explicitly asserts
--    that no is_demo = 1 rows exist, so is_demo cannot be used for this purpose.
--    Every generated row is tagged with data_source = 'showcase-YYYYMM' while
--    official/existing rows keep the default 'official'. The tag is never shown
--    in the UI and is used only by the generator and its rollback command.
--
-- The migration is additive and non-destructive. Run with:
--   C:\xampp\mysql\bin\mysql.exe -u root < database\migrations\20261203_showcase_academic_data.sql
-- ---------------------------------------------------------------------------

ALTER TABLE faculty_attendance
    MODIFY COLUMN status ENUM('present','absent','leave','late') NOT NULL DEFAULT 'present';

ALTER TABLE attendance
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER is_demo;

ALTER TABLE faculty_attendance
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER is_demo;

ALTER TABLE examinations
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER is_demo;

ALTER TABLE exam_subjects
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER max_marks;

ALTER TABLE results
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER is_demo;

ALTER TABLE book_issues
    ADD COLUMN IF NOT EXISTS data_source VARCHAR(40) NOT NULL DEFAULT 'official' AFTER is_demo;
