SELECT COUNT(*) AS failed_runs,
       SUM(CASE WHEN missed_grasp > 0
                  OR regrasps > 0
                  OR slipped > 0
                THEN 1 ELSE 0 END) AS flagged
FROM fleet
WHERE success = 0;
