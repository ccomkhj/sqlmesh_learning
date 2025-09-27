MODEL (
  name covid_demo.monthly_aggregates,
  kind FULL,
  grain (year_month, data_level, state),
  audits (
    assert_positive_values
  )
);

/* Create monthly aggregates by data level and state */
SELECT
  STRFTIME(timestamp, '%Y-%m') AS year_month,
  data_level,
  state,
  COUNT(*) AS days_reported,
  MAX(us_total_positive) AS max_positive_cases,
  MAX(us_total_death) AS max_deaths,
  SUM(us_total_positive_increase) AS total_positive_increase,
  SUM(us_total_death_increase) AS total_death_increase,
  AVG(us_total_hospitalized) AS avg_hospitalized
FROM covid_demo.daily_summary
GROUP BY
  STRFTIME(timestamp, '%Y-%m'),
  data_level,
  state