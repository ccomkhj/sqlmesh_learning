AUDIT (
  name assert_positive_values
);

SELECT
  *
FROM @this_model
WHERE
  max_positive_cases < 0
  OR max_deaths < 0
  OR total_positive_increase < 0
  OR total_death_increase < 0